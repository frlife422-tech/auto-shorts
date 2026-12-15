"""Pack / unpack the extracted Mixamo clips (motion data only, *.clip.json) as one encrypted file for the render farm.

The Mixamo licence lets us use the animations in our videos but not redistribute the files, so the repo only holds
assets/mixamo/clips.enc (AES-256-CBC, PBKDF2, via openssl). The key is the GitHub secret MIXAMO_KEY; locally it is
in ~/.mixamo/KEY (never committed). Without the key the farm renders with the procedural actions instead.

  python3 mixamo_bundle.py pack      # extract every clip in mixamo.LIB (needs bpy + the FBX files), write clips.enc
  python3 mixamo_bundle.py unpack    # MIXAMO_KEY env -> ~/.mixamo/*.clip.json
"""
import os, sys, io, json, tarfile, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'assets', 'mixamo', 'clips.enc')
D = os.environ.get('MIXAMO_DIR', os.path.expanduser('~/.mixamo'))


def _openssl(args, data, key):
    env = dict(os.environ, MXK=key)
    return subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-iter', '200000', '-pass', 'env:MXK'] + args,
                          input=data, capture_output=True, check=True, env=env).stdout


def pack():
    sys.path.insert(0, HERE)
    import bpy, mixamo
    names = sorted({f for f, *_ in mixamo.LIB.values()})
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tf:
        for n in names:
            mixamo.extract(n)
            tf.add(os.path.join(D, n + '.clip.json'), arcname=n + '.clip.json')
    key = open(os.path.join(D, 'KEY')).read().strip()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'wb').write(_openssl([], buf.getvalue(), key))
    print('packed', len(names), 'clips ->', os.path.relpath(OUT), os.path.getsize(OUT), 'bytes')


def unpack():
    key = os.environ.get('MIXAMO_KEY', '').strip()
    need = '--require' in sys.argv   # production renders: the procedural stand-ins fail QA, stop here with the reason
    if not key or not os.path.exists(OUT):
        print('mixamo: no key or bundle, procedural actions will be used')
        if need: sys.exit('mixamo: the MIXAMO_KEY secret is missing (GitHub > Settings > Secrets and variables > Actions)')
        return
    try: data = _openssl(['-d'], open(OUT, 'rb').read(), key)
    except subprocess.CalledProcessError:
        print('mixamo: wrong key, procedural actions will be used')
        if need: sys.exit('mixamo: the MIXAMO_KEY secret does not open assets/mixamo/clips.enc')
        return
    os.makedirs(D, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.endswith('.clip.json') and '/' not in m.name and '..' not in m.name:
                open(os.path.join(D, m.name), 'wb').write(tf.extractfile(m).read())
    print('mixamo: unpacked', len(os.listdir(D)), 'clips')


if __name__ == '__main__':
    {'pack': pack, 'unpack': unpack}[sys.argv[1]]()
