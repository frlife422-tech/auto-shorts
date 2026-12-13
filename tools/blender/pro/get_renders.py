"""Fetch the renders branch and decrypt the videos of one job.

    python3 tools/blender/pro/get_renders.py <jobs-name> <out_dir> [--key ~/.render_keys/render_priv.pem]

The render-pro workflow encrypts every mp4 to tools/blender/pro/render_pub.pem (the repo is public).
The private key never leaves the session; if it is lost, make a new pair and commit the new public key:
    openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out ~/.render_keys/render_priv.pem
    openssl pkey -in ~/.render_keys/render_priv.pem -pubout -out tools/blender/pro/render_pub.pem
Plain .mp4 files (renders made before encryption) are copied as they are.
"""
import os, subprocess, sys, shutil, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def main():
    a = sys.argv[1:]
    key = os.path.expanduser('~/.render_keys/render_priv.pem')
    if '--key' in a:
        i = a.index('--key'); key = os.path.expanduser(a[i + 1]); del a[i:i + 2]
    job, out = a[0], a[1]; os.makedirs(out, exist_ok=True)
    git = lambda *c: subprocess.check_output(('git', '-C', ROOT) + c)
    git('fetch', '-q', 'origin', '+renders:refs/remotes/origin/renders')   # explicit refspec: single-branch clones; + because renders is force-pushed
    names = [n.decode() for n in git('ls-tree', '--name-only', 'origin/renders', f'renders/{job}/').split()]
    tmp = tempfile.mkdtemp(); got = 0
    for n in names:
        base = os.path.basename(n)
        if base.endswith('.mp4'):
            open(os.path.join(out, base), 'wb').write(git('show', f'origin/renders:{n}')); got += 1
        elif base.endswith('.mp4.enc'):
            mp4 = base[:-4]; kf = os.path.join(tmp, 'k'); ef = os.path.join(tmp, 'e')
            open(kf, 'wb').write(git('show', f'origin/renders:{n[:-4]}.key')); open(ef, 'wb').write(git('show', f'origin/renders:{n}'))
            k = subprocess.check_output(['openssl', 'pkeyutl', '-decrypt', '-inkey', key, '-pkeyopt', 'rsa_padding_mode:oaep', '-in', kf]).decode()
            subprocess.check_call(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-pass', 'pass:' + k, '-in', ef, '-out', os.path.join(out, mp4)]); got += 1
    shutil.rmtree(tmp); print(f'{got} videos -> {out}')


if __name__ == '__main__':
    main()
