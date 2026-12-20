from __future__ import annotations

import json
import os
import signal
import subprocess
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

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


class QuietHlsHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(OUT), **kwargs)

    def log_message(self, *_args):
        pass

    def end_headers(self):
        # The playlist is a live resource. Do not let browsers or proxies pin an
        # old m3u8 response while the camera stream is being restarted.
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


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

    account = str(opts.get("account") or "").strip()
    password = str(opts.get("password") or "")
    if not account or not password:
        raise SystemExit("Set account and password in the app configuration")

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
        "default_quality": opts.get("quality", "sd"),
        "ffmpeg_path": "ffmpeg",
        # The upstream controller's keepalive traffic can extend its own idle
        # timer even after video has stopped. The watchdog below enforces a
        # separate video-frame timeout.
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

    if not config.device_id:
        print("Discovering cameras linked to the iCSee account...", flush=True)
        device_ids = discover_cloud_device_ids(config, timeout=30)
        if not device_ids:
            raise SystemExit("No cameras were returned by the iCSee account")
        config.device_id = device_ids[0]
        print(
            f"Found {len(device_ids)} camera(s); selecting the first camera automatically.",
            flush=True,
        )

    while not shutdown_event.is_set():
        session_stop = threading.Event()
        session_started = time.monotonic()
        last_video_at = [None]
        last_video_lock = threading.Lock()
        restart_reason = [""]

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
                # 0.1.5 could not sustain realtime transcoding on the target Pi:
                # the log showed x264 speed falling below 1.0x and the preview
                # becoming minutes stale. Reduce the workload for a live view.
                "-vf",
                "fps=10,scale=480:540:flags=fast_bilinear",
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
                "20",
                "-keyint_min",
                "10",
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
                print(f"Watchdog: {reason}; restarting the P2P session.", flush=True)
            session_stop.set()
            # If a blocked pipe write is holding the P2P reader, terminate
            # FFmpeg to release it; run_monitor_live_stream then sees stop_event.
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
                # Update the timestamp only after the write succeeds. If the
                # encoder falls behind and blocks this write, the watchdog will
                # terminate it instead of allowing an ever-growing live delay.
                ffmpeg.stdin.write(video)
            except (BrokenPipeError, OSError) as exc:
                request_restart(f"FFmpeg input pipe closed: {exc}")
                return False

            with last_video_lock:
                last_video_at[0] = time.monotonic()

            return True

        assembler = LiveXStreamHevcAssembler()
        watcher = threading.Thread(
            target=watchdog,
            name="video-watchdog",
            daemon=True,
        )
        watcher.start()

        try:
            capture = run_monitor_live_stream(
                config,
                quality=opts.get("quality", "sd"),
                stop_event=session_stop,
                status_callback=status,
                data_frame_callback=data,
            )
            error = describe_capture_failure(capture.result)
            if error:
                print("Capture ended: " + error, flush=True)
            print(
                f"Capture session ended; restart reason: "
                f"{restart_reason[0] or 'capture completed'}; "
                f"last video time: {last_video_at[0]}.",
                flush=True,
            )
            if playlist.exists():
                print(
                    f"HLS playlist created: {playlist} ({playlist.stat().st_size} bytes).",
                    flush=True,
                )
            else:
                print("HLS playlist not created; inspect FFmpeg diagnostics above.", flush=True)
        except MonitorCancelled:
            if restart_reason[0]:
                print(f"Capture cancelled by watchdog: {restart_reason[0]}", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"P2P error: {type(exc).__name__}: {exc}", flush=True)
        finally:
            session_stop.set()
            watcher.join(timeout=2)
            _stop_ffmpeg(ffmpeg)

        if not shutdown_event.is_set():
            print("Starting a fresh P2P session in 5 seconds.", flush=True)
            shutdown_event.wait(5)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: shutdown_event.set())
    signal.signal(signal.SIGINT, lambda *_: shutdown_event.set())
    try:
        main()
    finally:
        shutdown_event.set()
        http_server.shutdown()
