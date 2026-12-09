# post : halo (bloom) + grain de film, pour une lumière qui « bave » comme une vraie lueur
import sys, numpy as np
from PIL import Image, ImageFilter
def bloom(src, dst, seed=0):
    im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32)/255
    br = np.clip(a - 0.5, 0, 1)
    b1 = np.asarray(Image.fromarray((br*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(im.width/90))).astype(np.float32)/255
    b2 = np.asarray(Image.fromarray((br*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(im.width/14))).astype(np.float32)/255
    out = a + 1.0*b1 + 2.4*b2*np.array([1.0, 0.82, 0.6])
    rng = np.random.default_rng(seed); out += rng.normal(0, 0.012, out.shape[:2])[..., None]   # grain
    Image.fromarray((np.clip(out, 0, 1)*255).astype(np.uint8)).save(dst)
if __name__ == '__main__': bloom(sys.argv[1], sys.argv[2])
