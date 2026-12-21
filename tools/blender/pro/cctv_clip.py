"""P002 beat 4 asset: the security-camera clip of Brutus sleepwalking (rendered by director.py from episodes/v2/CAM02*)
finished as grainy black-and-white CCTV footage with the "03:07" timestamp, then used as a MOVIE texture on the CRT.

    QUAT=... LANGV=pt EP=CAM02 SEG=0 OUT=/tmp/cam02 QA=warn RES=640x480 python3 director.py   # 72 frames
    python3 cctv_clip.py /tmp/cam02 assets/generated/p002_cam_0307.mp4
"""
import os, subprocess, sys

src, dst = sys.argv[1], sys.argv[2]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FONT = os.path.join(ROOT, 'assets', 'fonts', 'InterDisplay-Black.otf')
for p in (FONT, os.path.join(src, 'f_0001.png')):
    if not os.path.exists(p): raise FileNotFoundError(p)
txt = lambda t, x, y, s, extra='': (f"drawtext=fontfile={FONT}:text='{t}':x={x}:y={y}:fontsize={s}:fontcolor=white@0.92:"
                                    f"borderw=2:bordercolor=black@0.6{extra}")
vf = ','.join([
    'format=yuv444p', 'hue=s=0',                               # black and white (chroma neutral)
    'eq=contrast=1.35:brightness=0.04:gamma=1.1',
    'noise=c0s=26:c0f=t+u',                                    # temporal grain on luma
    "geq=lum='lum(X,Y)*(0.80+0.20*mod(Y,3)/2)':cb=128:cr=128",   # scanlines
    'vignette=PI/3.6',
    txt('CAM 02', 22, 18, 26),
    txt('03\\:07\\:%{eif\\:12+t*1\\:d\\:2}', 'w-tw-22', 18, 30),   # 03:07:12 -> seconds tick
    txt('REC', 22, 'h-48', 26, ":enable='lt(mod(t,1),0.6)'"),
    txt('21/12', 'w-tw-22', 'h-48', 24),
    'format=yuv420p'])
os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', os.path.join(src, 'f_%04d.png'), '-vf', vf,
                '-c:v', 'libx264', '-crf', '18', '-an', dst], check=True)
print('wrote', dst)
