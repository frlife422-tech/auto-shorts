"""Turn a render-pro job's chunks into the finished short.

    python3 tools/blender/pro/finish_episode.py EP LANG OUT_DIR

1. fetch + decrypt renders/<EP>_<LANG>/ (get_renders.py), then renders/<EP>_<LANG>_fix/ over it if present
2. join each scene's RANGE chunks (<EP>_<LANG>_s<k>__NNN.mp4, in order) into s<k>.mp4 - stream copy, no re-encode;
   checks every scene has exactly the frame count scene.py's timeline says
3. scene.py TL=only per scene -> s<k>/timeline.json (needs the voices in voices/<EP>/<LANG>)
4. cover still (<EP>_<LANG>_thumb.mp4) -> thumb.png
5. episode.py assemble -> OUT_DIR/<EP>_<LANG>.mp4 (+ _timeline.json, _cover.jpg)
"""
import os, sys, glob, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))


def frames(mp4):
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                                        'stream=nb_read_packets', '-of', 'csv=p=0', mp4]).decode().strip())


def main(ep, lang, out):
    raw = os.path.join(out, 'raw'); job = f'{ep}_{lang}'
    os.makedirs(raw, exist_ok=True)
    subprocess.check_call([sys.executable, os.path.join(HERE, 'get_renders.py'), job, raw])
    # re-rendered chunks (episode.py fixjobs -> renders/<job>_fix/, same shot names) replace the originals
    subprocess.call([sys.executable, os.path.join(HERE, 'get_renders.py'), job + '_fix', raw])
    env = dict(os.environ, QUAT=os.environ.get('QUAT', os.path.join(HERE, '..', '..', '..', 'assets', 'quaternius')))
    k, bad = 0, []
    while glob.glob(os.path.join(raw, f'{job}_s{k}__*.mp4')):
        parts = sorted(glob.glob(os.path.join(raw, f'{job}_s{k}__*.mp4')))
        lst = os.path.join(out, f's{k}.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
        mp4 = os.path.join(out, f's{k}.mp4')
        subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', mp4])
        sd = os.path.join(out, f's{k}')
        subprocess.check_call([sys.executable, os.path.join(HERE, 'scene.py'), '--', sd, ep, lang, '0'],
                              env=dict(env, SCENE=str(k), TL='only'), cwd=HERE, stdout=subprocess.DEVNULL)
        want = json.load(open(os.path.join(sd, 'timeline.json')))['frames']; got = frames(mp4)
        print(f'scene {k}: {len(parts)} chunks, {got} frames (timeline {want})')
        if got != want: bad.append((k, got, want))
        k += 1
    if bad: sys.exit(f'frame count mismatch {bad}: a chunk is missing or short')
    th = os.path.join(raw, f'{job}_thumb.mp4')
    if os.path.exists(th):
        subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-i', th, '-frames:v', '1', os.path.join(out, 'thumb.png')])
    subprocess.check_call([sys.executable, os.path.join(HERE, 'episode.py'), 'assemble', ep, lang, out,
                           os.path.join(out, f'{job}.mp4')], cwd=HERE)


if __name__ == '__main__':
    main(*sys.argv[1:4])
