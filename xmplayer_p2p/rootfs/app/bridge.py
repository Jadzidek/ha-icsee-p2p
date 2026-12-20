from __future__ import annotations
import json, os, signal, subprocess, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from xmplayer.config.loader import load_monitor_config
from xmplayer.core.service import run_monitor_live_stream, discover_cloud_device_ids, MonitorCaptureError, MonitorCancelled, describe_capture_failure, CaptureArtifacts
from xmplayer.media.live_hevc import LiveXStreamHevcAssembler

DATA=Path('/data'); OUT=Path('/share/xmplayer_p2p'); OUT.mkdir(parents=True,exist_ok=True)
stop=threading.Event(); ff=None
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
os.chdir(OUT)
threading.Thread(target=lambda: ThreadingHTTPServer(('0.0.0.0',8099),Quiet).serve_forever(),daemon=True).start()

def main():
    global ff
    opts=json.load(open('/data/options.json'))
    if not opts.get('account') or not opts.get('password'):
        raise SystemExit('Set account and password in add-on configuration')
    (DATA/'login.txt').write_text(opts['account']+'\n'+opts['password']+'\n')
    cfg={"device_id":opts.get('camera_id',''),"device_name":"iCSee camera","cloud_login_file":"/data/login.txt","runtime_mode":"experimental_current","controller_profile":"app_reference_first_6611","default_quality":opts.get('quality','sd'),"ffmpeg_path":"ffmpeg","capture_seconds":40,"max_frames":65536,"attempts":2,"playback_fps":12,"display_mode":"stacked_split","paths":{"logs_dir":"/data/logs","screenshots_dir":"/data/screenshots"},"connection_mode":"account"}
    Path('/data/desktop_monitor.json').write_text(json.dumps(cfg))
    config=load_monitor_config('/data/desktop_monitor.json')
    if not config.device_id:
        print('Discovering cameras linked to the iCSee account...', flush=True)
        device_ids=discover_cloud_device_ids(config, timeout=30)
        if not device_ids:
            raise SystemExit('No cameras were returned by the iCSee account')
        config.device_id=device_ids[0]
        print(f'Found {len(device_ids)} camera(s); selecting the first camera automatically.', flush=True)
    while not stop.is_set():
        assembler=LiveXStreamHevcAssembler()
        playlist=OUT/'index.m3u8'
        for p in OUT.glob('*'): p.unlink(missing_ok=True)
        segment_pattern=str(OUT/'segment_%05d.ts')
        ff=subprocess.Popen([
            'ffmpeg','-hide_banner','-loglevel','info',
            '-fflags','+genpts','-probesize','10M','-analyzeduration','10M',
            '-f','hevc','-r','15','-i','pipe:0',
            '-an','-c:v','libx264','-preset','veryfast','-tune','zerolatency',
            '-pix_fmt','yuv420p','-sc_threshold','0',
            '-f','hls','-hls_time','2','-hls_list_size','6',
            '-hls_flags','delete_segments+append_list+independent_segments',
            '-hls_segment_filename',segment_pattern,str(playlist)
        ],stdin=subprocess.PIPE,bufsize=0)
        ffmpeg_ref=ff
        video_bytes=0
        first_video_logged=False
        def status(state,detail): print(f'{state}: {detail}',flush=True)
        def data(payload,key):
            nonlocal video_bytes, first_video_logged
            if stop.is_set() or ffmpeg_ref.poll() is not None: return False
            if key: assembler.set_random_str(key)
            video,audio=assembler.push_media_payload(payload)
            if video:
                try:
                    ffmpeg_ref.stdin.write(video)
                    video_bytes += len(video)
                    if not first_video_logged:
                        first_video_logged=True
                        print(f'HEVC: first Annex-B video data received ({len(video)} bytes); forwarding to FFmpeg.',flush=True)
                    elif video_bytes and video_bytes % (1024*1024) < len(video):
                        print(f'HEVC: forwarded {video_bytes} bytes to FFmpeg.',flush=True)
                except (BrokenPipeError,OSError) as exc:
                    print(f'FFmpeg input closed: {exc}',flush=True)
                    return False
            return bool(video or audio)
        try:
            cap=run_monitor_live_stream(config,quality=opts.get('quality','sd'),stop_event=stop,status_callback=status,data_frame_callback=data)
            err=describe_capture_failure(cap.result)
            if err: print('Capture ended: '+err,flush=True)
            print(f'Capture session ended; total HEVC bytes forwarded: {video_bytes}.',flush=True)
            if playlist.exists():
                print(f'HLS playlist created: {playlist} ({playlist.stat().st_size} bytes).',flush=True)
            else:
                print('HLS playlist not created; inspect FFmpeg diagnostics above.',flush=True)
        except (MonitorCancelled,): pass
        except Exception as e: print('P2P error: '+str(e),flush=True)
        finally:
            if ff and ff.poll() is None:
                try: ff.stdin.close()
                except Exception: pass
                try: ff.wait(timeout=5)
                except Exception: ff.kill()
        if not stop.is_set(): time.sleep(10)

if __name__=='__main__':
    signal.signal(signal.SIGTERM,lambda *_: stop.set())
    main()
