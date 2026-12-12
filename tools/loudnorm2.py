# Two-pass loudness normalisation of a finished video's audio (video stream copied). Usage: python3 tools/loudnorm2.py in.mp4 [out.mp4]
# Target: -14 LUFS integrated, true peak <= -1.5 dBTP (YouTube/TikTok/Instagram normalise to about -14; the peak margin keeps
# their AAC/Opus transcodes from clipping). Without out.mp4 the input file is replaced.
import json, os, re, subprocess, sys

I, TP, LRA = -14.0, -1.5, 11.0


def normalize(src, dst=None):
    dst = dst or src
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', src, '-vn', '-af', f'loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(re.findall(r'\{[^{}]*\}', o)[-1])
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          "alimiter=limit=0.75:level=false:attack=1:release=60,aresample=48000")   # loudnorm runs at 192 kHz: the limiter there acts on true peaks
    tmp = dst + '.ln.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-map', '0:v?', '-map', '0:a', '-c:v', 'copy', '-af', af,
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, dst)
    return float(m['input_i']), float(m['input_tp'])


if __name__ == '__main__':
    i, tp = normalize(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f'was {i} LUFS / {tp} dBTP -> {I} LUFS / <= {TP} dBTP')
