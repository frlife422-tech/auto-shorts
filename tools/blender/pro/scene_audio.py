"""Mix a scene's dialogue (timeline.json from scene.py) and mux it with the rendered video.

    python3 scene_audio.py <timeline.json> <video.mp4> <out.mp4> [music.mp3]
Voices placed at their start times; optional music bed at -24 dB under the voices (ducked by sidechain);
final loudness -14 LUFS / -1.5 dBTP via tools/loudnorm2.py.
"""
import json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def main(tl, video, out, music=None):
    T = json.load(open(tl)); dur = T['frames'] / T['fps']
    inputs, filt, labs = ['-i', video], [], []
    for k, l in enumerate(T['lines']):
        inputs += ['-i', l['wav']]; d = int(l['t0'] * 1000)
        filt.append(f'[{k + 1}:a]aresample=48000,aformat=channel_layouts=mono,adelay={d}|{d}[v{k}]'); labs.append(f'[v{k}]')
    filt.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0,apad,atrim=0:{dur:.3f}[vox]")
    if music:
        n = len(T['lines']) + 1; inputs += ['-stream_loop', '-1', '-i', music]
        filt.append(f'[{n}:a]atrim=0:{dur:.3f},volume=0.12,afade=t=in:d=0.5,afade=t=out:st={max(0, dur - 1):.3f}:d=1[mb]')
        filt.append('[vox]asplit[vx][sc]'); filt.append('[mb][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md]')
        filt.append('[vx][md]amix=inputs=2:normalize=0[a]')
    else:
        filt.append('[vox]anull[a]')
    subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[a]',
                           '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{dur:.3f}', out])
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import loudnorm2
    print('loudness', loudnorm2.normalize(out))


if __name__ == '__main__':
    main(*sys.argv[1:5])
