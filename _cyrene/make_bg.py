# -*- coding: utf-8 -*-
"""把新给的昔涟截图处理成 BetterGI 昔涟版的主窗口背景与首页横幅。

处理原则（第二版，刻意做轻）：
- 只裁掉游戏截图左下角的 UID 水印，再回缩到 1920x1080
- 极轻的高斯模糊去掉 JPEG 噪点，不做压白曲线，保留画面原本的通透感
- 对比与饱和各提一点，遮罩压下去之后才不会发灰
- 左边缘压一层柔和暗角，导航栏文字有托底
"""
import numpy as np
from PIL import Image, ImageFilter

SRC = r"C:\Users\Administrator\.dsh\attachments\v1\objects\75\758121e7d93625908e69169f65c5194ac6943db7af05900f32baa115bb72d968"
OUT_DIR = r"E:\bgi-src\BetterGenshinImpact\Resources\Images"


def load_cropped():
    im = Image.open(SRC).convert("RGB")
    w, h = im.size
    im = im.crop((0, 0, w, h - 64)).resize((1920, 1080), Image.LANCZOS)
    return im


def tone(im: Image.Image) -> Image.Image:
    a = np.asarray(im, dtype=np.float32) / 255.0
    # 对比 1.06（围绕中灰），饱和 1.08
    a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1)
    lum = a.dot(np.array([0.299, 0.587, 0.114], dtype=np.float32))[..., None]
    a = np.clip(lum + (a - lum) * 1.08, 0, 1)
    return Image.fromarray((a * 255).round().astype(np.uint8))


def left_shade(im: Image.Image, max_alpha=0.18, span=0.42) -> Image.Image:
    a = np.asarray(im, dtype=np.float32)
    w = a.shape[1]
    x = np.arange(w, dtype=np.float32) / w
    t = np.clip(1.0 - x / span, 0.0, 1.0) ** 1.5
    alpha = (t * max_alpha)[None, :, None]
    return Image.fromarray(np.clip(a * (1 - alpha), 0, 255).round().astype(np.uint8))


def main():
    im = load_cropped().filter(ImageFilter.GaussianBlur(0.4))
    im = tone(im)
    im = left_shade(im)
    im.save(f"{OUT_DIR}\\cyrene-background.jpg", quality=92, optimize=True, subsampling=1)
    print("background ->", im.size)

    banner = im.crop((0, 10, 1920, 394)).resize((1920, 384), Image.LANCZOS)
    banner.save(f"{OUT_DIR}\\banner.jpg", quality=92, optimize=True, subsampling=1)
    print("banner ->", banner.size)


if __name__ == "__main__":
    main()
