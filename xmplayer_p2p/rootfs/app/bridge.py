from __future__ import annotations

import json
import re
import signal
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from http_security import authorized_resource

from xmplayer.config.loader import load_monitor_config
from xmplayer.core.service import (
    MonitorCancelled,
    describe_capture_failure,
    discover_cloud_device_ids,
    run_monitor_live_stream,
)
from xmplayer.media.live_hevc import LiveXStreamHevcAssembler


DATA = Path("/data")
OUT = Path("/share/xmplayer_p2p")
OUT.mkdir(parents=True, exist_ok=True)

shutdown_event = threading.Event()
stream_demand = threading.Event()
request_state_lock = threading.Lock()
last_hls_request_at = [None]
session_active_event = threading.Event()
video_active_event = threading.Event()
API_TOKEN = ""

# Keep the cellular stream alive only while an authenticated HLS client polls
# the playlist or fetches one of its media segments.
HLS_IDLE_TIMEOUT_SECONDS = 60
PLAYLIST_START_TIMEOUT_SECONDS = 55


class QuietHlsHandler(BaseHTTPRequestHandler):
    """Serve only authenticated health, playlist and HLS segment resources."""

    def log_message(self, *_args):
        # The request path contains the bearer token; never write it to logs.
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def _note_hls_request(self):
        with request_state_lock:
            last_hls_request_at[0] = time.monotonic()
        stream_demand.set()

    def _send_starting_response(self, head_only=False):
        body = b"iCSee P2P stream is starting; retry shortly.\\n"
        self.send_response(503, "Live stream is starting")
        self.send_header("Retry-After", "2")
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not head_only:
            try:
                self.wfile.write(body)
            except OSError:
                pass

    def _send_not_found(self, head_only=False):
        body = b"Not found.\\n"
        self.send_response(404)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not head_only:
            try:
                self.wfile.write(body)
            except OSError:
                pass

    def _serve_file(self, path: Path, content_type: str, head_only=False):
        try:
            file_size = path.stat().st_size
            if not path.is_file():
                raise FileNotFoundError(path)
        except OSError:
            if content_type == "application/vnd.apple.mpegurl":
                self._send_starting_response(head_only)
            else:
                self._send_not_found(head_only)
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(file_size))
        self.end_headers()
        if head_only:
            return

        try:
            with path.open("rb") as media_file:
                while chunk := media_file.read(64 * 1024):
                    self.wfile.write(chunk)
        except (BrokenPipeError, ConnectionResetError, OSError):
            # A client closing its preview is expected; watchdog handles demand.
            pass

    def _dispatch(self, head_only=False):
        resource = authorized_resource(self.path, API_TOKEN)
        if resource is None:
            self._send_not_found(head_only)
            return

        if resource == "/health":
            if video_active_event.is_set():
                status = "streaming"
            elif session_active_event.is_set():
                status = "starting"
            else:
                status = "idle"
            body = json.dumps(
                {
                    "ok": True,
                    "status": status,
                    "output_fps": 7,
                    "width": 480,
                    "height": 540,
                }
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not head_only:
                try:
                    self.wfile.write(body)
                except OSError:
                    pass
            return

        if resource == "/index.m3u8":
            self._note_hls_request()
            deadline = time.monotonic() + PLAYLIST_START_TIMEOUT_SECONDS
            playlist = OUT / "index.m3u8"

            # A playlist request starts P2P. Keep it open briefly while HLS
            # output is created; retry with 503 if startup is not ready yet.
            while not shutdown_event.is_set():
                try:
                    if playlist.is_file() and playlist.stat().st_size > 0:
                        self._serve_file(
                            playlist, "application/vnd.apple.mpegurl", head_only
                        )
                        return
                except FileNotFoundError:
                    pass

                if time.monotonic() >= deadline:
                    self._send_starting_response(head_only)
                    return
                time.sleep(0.25)

            self._send_starting_response(head_only)
            return

        # The allow-list guarantees this is a single generated segment filename.
        self._note_hls_request()
        self._serve_file(OUT / resource.lstrip("/"), "video/mp2t", head_only)

    def do_GET(self):
        self._dispatch()

    def do_HEAD(self):
        self._dispatch(head_only=True)


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


http_server = ReusableThreadingHTTPServer(("0.0.0.0", 8099), QuietHlsHandler)
threading.Thread(
    target=http_server.serve_forever,
    name="hls-http-server",
    daemon=True,
).start()


def _remove_previous_hls_files() -> None:
    for path in OUT.iterdir():
        if path.is_file():
            try:
                path.unlink()
            except FileNotFoundError:
                pass


def _stop_ffmpeg(process: subprocess.Popen | None) -> None:
    if process is None:
        return

    if process.poll() is None:
        try:
            if process.stdin:
                process.stdin.close()
        except (BrokenPipeError, OSError):
            pass

        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2)


def main():
    options_path = DATA / "options.json"
    with options_path.open("r", encoding="utf-8") as handle:
        opts = json.load(handle)

    global API_TOKEN
    account = str(opts.get("account") or "").strip()
    password = str(opts.get("password") or "")
    API_TOKEN = str(opts.get("api_token") or "").strip()
    if not account or not password:
        raise SystemExit("Set account and password in the app configuration")
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}", API_TOKEN):
        raise SystemExit(
            "Set api_token to a random 32-128 character value using letters, digits, _ or -"
        )

    (DATA / "login.txt").write_text(
        account + "\n" + password + "\n",
        encoding="utf-8",
    )

    config_data = {
        "device_id": str(opts.get("camera_id") or "").strip(),
        "device_name": "iCSee camera",
        "cloud_login_file": "/data/login.txt",
        "runtime_mode": "experimental_current",
        "controller_profile": "app_reference_first_6611",
        "default_quality": "sd",
        "ffmpeg_path": "ffmpeg",
        "capture_seconds": 40,
        "max_frames": 65536,
        "attempts": 2,
        "playback_fps": 12,
        "display_mode": "stacked_split",
        "paths": {
            "logs_dir": "/data/logs",
            "screenshots_dir": "/data/screenshots",
        },
        "connection_mode": "account",
    }
    config_path = DATA / "desktop_monitor.json"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")
    config = load_monitor_config(config_path)

    print(
        "On-demand mode ready. Waiting for an HLS client request; "
        "no camera/P2P session is active while idle.",
        flush=True,
    )

    while not shutdown_event.is_set():
        # Keep only the tiny local HTTP listener alive until an HLS player asks
        # for the playlist. No cloud discovery or video relay is started here.
        if not stream_demand.wait(timeout=1):
            continue
        stream_demand.clear()

        if shutdown_event.is_set():
            break

        if not config.device_id:
            try:
                print("HLS client requested video; discovering iCSee cameras...", flush=True)
                device_ids = discover_cloud_device_ids(config, timeout=30)
                if not device_ids:
                    print("No cameras were returned by the iCSee account.", flush=True)
                    continue
                config.device_id = device_ids[0]
                print(
                    f"Found {len(device_ids)} camera(s); selecting the first camera automatically.",
                    flush=True,
                )
            except Exception as exc:  # noqa: BLE001
                print(f"Camera discovery failed: {type(exc).__name__}: {exc}", flush=True)
                continue

        session_stop = threading.Event()
        session_started = time.monotonic()
        last_video_at = [None]
        last_video_lock = threading.Lock()
        restart_reason = [""]

        video_active_event.clear()
        _remove_previous_hls_files()
        playlist = OUT / "index.m3u8"
        segment_pattern = str(OUT / "segment_%05d.ts")

        ffmpeg = subprocess.Popen(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "info",
                "-fflags",
                "+genpts",
                "-probesize",
                "8M",
                "-analyzeduration",
                "8M",
                "-f",
                "hevc",
                "-r",
                "15",
                "-i",
                "pipe:0",
                "-vf",
                "fps=7,scale=480:540:flags=fast_bilinear",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "ultrafast",
                "-tune",
                "zerolatency",
                "-crf",
                "30",
                "-pix_fmt",
                "yuv420p",
                "-g",
                "14",
                "-keyint_min",
                "7",
                "-sc_threshold",
                "0",
                "-f",
                "hls",
                "-hls_time",
                "2",
                "-hls_list_size",
                "5",
                "-hls_delete_threshold",
                "2",
                "-hls_flags",
                "delete_segments+independent_segments",
                "-hls_segment_filename",
                segment_pattern,
                str(playlist),
            ],
            stdin=subprocess.PIPE,
            bufsize=0,
        )

        def status(state, detail):
            print(f"{state}: {detail}", flush=True)

        def request_restart(reason):
            if not restart_reason[0]:
                restart_reason[0] = reason
                print(f"Watchdog: {reason}; stopping the P2P session.", flush=True)
            session_stop.set()
            if ffmpeg.poll() is None:
                try:
                    ffmpeg.terminate()
                except OSError:
                    pass

        def watchdog():
            while not session_stop.wait(1):
                if shutdown_event.is_set():
                    request_restart("Home Assistant is stopping the app")
                    return
                if ffmpeg.poll() is not None:
                    request_restart(f"FFmpeg exited with code {ffmpeg.returncode}")
                    return

                now = time.monotonic()

                # Stop the cellular stream when the last HLS client disappears.
                with request_state_lock:
                    last_request = last_hls_request_at[0]
                if (
                    last_request is not None
                    and now - last_request > HLS_IDLE_TIMEOUT_SECONDS
                ):
                    request_restart(
                        f"no HLS playlist/segment requests for "
                        f"{int(now - last_request)}s"
                    )
                    return

                with last_video_lock:
                    last_video = last_video_at[0]

                if last_video is None:
                    idle_seconds = now - session_started
                    if idle_seconds > 90:
                        request_restart(
                            f"no decoded video received during startup ({int(idle_seconds)}s)"
                        )
                        return
                else:
                    idle_seconds = now - last_video
                    if idle_seconds > 20:
                        request_restart(
                            f"no video data successfully forwarded for {int(idle_seconds)}s"
                        )
                        return

        def data(payload, key):
            if shutdown_event.is_set() or session_stop.is_set() or ffmpeg.poll() is not None:
                return False

            if key:
                assembler.set_random_str(key)

            video, _audio = assembler.push_media_payload(payload)
            if not video:
                return False

            try:
                ffmpeg.stdin.write(video)
            except (BrokenPipeError, OSError) as exc:
                request_restart(f"FFmpeg input pipe closed: {exc}")
                return False

            with last_video_lock:
                last_video_at[0] = time.monotonic()
            video_active_event.set()

            return True

        assembler = LiveXStreamHevcAssembler()
        watcher = threading.Thread(
            target=watchdog,
            name="video-watchdog",
            daemon=True,
        )
        watcher.start()

        try:
            session_active_event.set()
            print("Starting on-demand iCSee P2P video session.", flush=True)
            capture = run_monitor_live_stream(
                config,
                quality="sd",
                stop_event=session_stop,
                status_callback=status,
                data_frame_callback=data,
            )
            error = describe_capture_failure(capture.result)
            if error:
                print("Capture ended: " + error, flush=True)
            print(
                f"Capture session ended; reason: "
                f"{restart_reason[0] or 'capture completed'}; "
                f"last video time: {last_video_at[0]}.",
                flush=True,
            )
        except MonitorCancelled:
            if restart_reason[0]:
                print(f"Capture cancelled: {restart_reason[0]}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"P2P error: {type(exc).__name__}: {exc}", flush=True)
        finally:
            session_active_event.clear()
            video_active_event.clear()
            session_stop.set()
            watcher.join(timeout=2)
            _stop_ffmpeg(ffmpeg)

        # A player may still be requesting the playlist while a stale stream is
        # being recovered. Reconnect promptly only if there was a recent HLS
        # request. Otherwise clear the files and return to the idle wait state.
        with request_state_lock:
            last_request = last_hls_request_at[0]
        client_active = (
            last_request is not None
            and time.monotonic() - last_request <= HLS_IDLE_TIMEOUT_SECONDS
        )

        if shutdown_event.is_set():
            break

        if client_active:
            print("HLS client is still active; retrying the P2P session in 5 seconds.", flush=True)
            shutdown_event.wait(5)
            stream_demand.set()
        else:
            print(
                "No HLS clients remain. P2P and FFmpeg are stopped; "
                "waiting for the next playlist request.",
                flush=True,
            )
            stream_demand.clear()
            video_active_event.clear()
            _remove_previous_hls_files()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: shutdown_event.set())
    signal.signal(signal.SIGINT, lambda *_: shutdown_event.set())
    try:
        main()
    finally:
        shutdown_event.set()
        http_server.shutdown()
