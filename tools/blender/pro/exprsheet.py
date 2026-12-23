"""Sheet of the 11 official expressions of every named character: python3 exprsheet.py <out.jpg> <keys> [px]  (faces only, no 3D)."""
import sys
from PIL import Image, ImageDraw, ImageFont
import cast, faces, bpy
from wear import Actor

if __name__ == '__main__':
    out, K = sys.argv[1], sys.argv[2].split(','); n = int(sys.argv[3]) if len(sys.argv) > 3 else 170; E = [e for e in faces.CORE if e != 'neutral'][:11]; bpy.ops.wm.read_factory_settings(use_empty=True)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17); W = Image.new('RGB', (150 + n * len(E), 34 + n * len(K)), (28, 32, 40)); d = ImageDraw.Draw(W); [d.text((150 + n * i + 8, 8), e, font=F, fill=(255, 210, 63)) for i, e in enumerate(E)]
    for j, k in enumerate(K):
        s = {'bix': 0xf2c6a0, 'brutus': 0xe8b48c}.get(k) or (cast.build(k), cast.CAST[k]['skin'])[1]; bg = ((s >> 16) & 255, (s >> 8) & 255, s & 255); d.text((8, 34 + n * j + n // 2 - 8), k, font=F, fill=(255, 255, 255))
        for i, e in enumerate(E): t = Image.new('RGBA', (n - 6, n - 6), bg + (255,)); im = faces.draw(k, emo=e).resize((n - 6, n - 6), Image.LANCZOS); t.alpha_composite(im); W.paste(t.convert('RGB'), (150 + n * i + 3, 34 + n * j + 3))
    W.save(out, quality=90); print(W.size)
