"""Resize a downloaded Drive photo for use as a cover background.

    python3 _gen/bg/prep.py <input-file> <drive-file-id>

Writes _gen/bg/<drive-file-id>.jpg (longest side 1600px, JPEG q85) and prints the path to put in the article's cover.bg.
"""
import sys, os
from PIL import Image, ImageOps
src, fid = sys.argv[1], sys.argv[2]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), fid + '.jpg')
im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
im.thumbnail((1600, 1600))
im.save(out, 'JPEG', quality=85)
print('_gen/bg/' + fid + '.jpg', im.size)
