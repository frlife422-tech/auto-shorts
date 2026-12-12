# Pre-flight checks for a finished short before it is posted. Usage: python3 tools/qa_video.py video.mp4 [--json out.json] [--strict]
# Errors block posting (exit 1 with --strict); warnings are things to look at.
#   format   : 1080x1920, 24-60 fps, H.264 yuv420p, AAC audio present, duration 15-179 s (Shorts limit is 3 min)
#   picture  : black frames (>0.15 s), frozen picture (>1.2 s), very dark or blown-out average
#   sound    : integrated loudness near -14 LUFS (platform normalisation target), true peak <= -1 dBTP,
#              silence gaps > 1.5 s, audio shorter than the video
import json, re, subprocess, sys


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    return p.stdout + p.stderr


def probe(path):
    out = run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', path])
    return json.loads(out)


def check(path):
    err, warn, info = [], [], {}
    pr = probe(path); fmt = pr.get('format', {}); dur = float(fmt.get('duration', 0)); info['duration'] = round(dur, 2)
    v = next((s for s in pr['streams'] if s['codec_type'] == 'video'), None)
    a = next((s for s in pr['streams'] if s['codec_type'] == 'audio'), None)
    if not v: return ['no video stream'], [], info
    w, h = int(v['width']), int(v['height']); num, den = map(int, v['r_frame_rate'].split('/')); fps = num / den
    info.update(size=f'{w}x{h}', fps=round(fps, 2), vcodec=v['codec_name'], pix=v.get('pix_fmt'))
    if (w, h) != (1080, 1920): err.append(f'resolution {w}x{h}, want 1080x1920')
    if not 23.9 <= fps <= 60.1: err.append(f'fps {fps:.2f}')
    if v['codec_name'] != 'h264' or v.get('pix_fmt') != 'yuv420p': warn.append(f"codec {v['codec_name']}/{v.get('pix_fmt')} (h264/yuv420p plays everywhere)")
    if dur < 15: warn.append(f'short duration {dur:.1f}s')
    if dur > 179: err.append(f'duration {dur:.1f}s is over the 3-minute Shorts limit')
    if not a: err.append('no audio stream')
    else:
        info['acodec'] = a['codec_name']
        ad = float(a.get('duration', dur))
        if ad < dur - 0.3: err.append(f'audio ends {dur - ad:.1f}s before the video')
    # picture: black + frozen segments, average brightness
    o = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vf', 'blackdetect=d=0.15:pix_th=0.06,freezedetect=n=0.0015:d=1.2,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-',
             '-an', '-f', 'null', '-'])
    for m in re.finditer(r'black_start:([\d.]+) black_end:([\d.]+)', o):
        s, e = float(m.group(1)), float(m.group(2))
        (err if s > 0.05 or e - s > 0.5 else warn).append(f'black frames {s:.2f}-{e:.2f}s')
    for m in re.finditer(r'freeze_start: ([\d.]+)', o):
        warn.append(f'frozen picture from {float(m.group(1)):.2f}s (static shot or a stall?)')
    ys = [float(x) for x in re.findall(r'YAVG=([\d.]+)', o)]
    if ys:
        mean = sum(ys) / len(ys); info['luma_mean'] = round(mean, 1)
        if mean < 30: warn.append(f'very dark overall (mean luma {mean:.0f}/255)')
        if mean > 200: warn.append(f'very bright overall (mean luma {mean:.0f}/255)')
    if a:
        o = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-vn', '-af', 'ebur128=peak=true,silencedetect=n=-45dB:d=1.5', '-f', 'null', '-'])
        mi = re.findall(r'I:\s+(-?[\d.]+) LUFS', o); mp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)
        if mi:
            lufs = float(mi[-1]); info['lufs'] = lufs
            if lufs < -18 or lufs > -11: warn.append(f'loudness {lufs} LUFS (aim for about -14)')
            if lufs < -24: err.append(f'far too quiet ({lufs} LUFS)')
        if mp:
            tp = float(mp[-1]); info['true_peak'] = tp
            if tp > -0.5: err.append(f'true peak {tp} dBTP (clipping risk after platform transcode; keep <= -1)')
            elif tp > -1.0: warn.append(f'true peak {tp} dBTP')
        for m in re.finditer(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', o):
            s, e = float(m.group(1)), float(m.group(2))
            if e - s > 1.5: warn.append(f'silence {s:.1f}-{e:.1f}s')
    return err, warn, info


if __name__ == '__main__':
    path = sys.argv[1]; err, warn, info = check(path)
    print(json.dumps(info))
    for e in err: print('ERROR  ', e)
    for w_ in warn: print('warning', w_)
    print('OK' if not err else 'BLOCKED', f'({len(err)} errors, {len(warn)} warnings)')
    if '--json' in sys.argv:
        json.dump({'file': path, 'info': info, 'errors': err, 'warnings': warn}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    if '--strict' in sys.argv and err: sys.exit(1)
