# -*- coding: utf-8 -*-
"""生成首页专用横幅：1920x384。

人物与笼子整体右移，左侧露出原图的白墙渐变，正好给「昔涟 BetterGI」白字当底。
"""
import numpy as np
from PIL import Image, ImageFilter

SRC = r"C:\Users\Administrator\.dsh\attachments\v1\objects\75\758121e7d93625908e69169f65c5194ac6943db7af05900f32baa115bb72d968"
OUT = r"E:\bgi-src\BetterGenshinImpact\Resources\Images\banner.jpg"
W, H = 1920, 384
SUB_W = 1500          # 主体宽度，其余留白


def main():
    im = Image.open(SRC).convert("RGB")
    im = im.crop((0, 0, im.width, im.height - 64))     # 去 UID
    band_h = int(im.width * H / W)
    band = im.crop((0, 430, im.width, 430 + band_h)).resize((SUB_W, H), Image.LANCZOS)

    # 左白墙：取主体最左一列横向拉伸，保证与主体同色系
    wall = band.crop((0, 0, 2, H)).resize((W - SUB_W, H), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H))
    canvas.paste(wall, (0, 0))
    canvas.paste(band, (W - SUB_W, 0))

    # 接缝柔化：在边界附近做一条窄带模糊
    seam_x = W - SUB_W
    strip = canvas.crop((seam_x - 60, 0, seam_x + 60, H)).filter(ImageFilter.GaussianBlur(12))
    canvas.paste(strip, (seam_x - 60, 0))

    a = np.asarray(canvas, dtype=np.float32) / 255.0
    lum = a.dot(np.array([0.299, 0.587, 0.114], dtype=np.float32))[..., None]
    a = np.clip((a - 0.5) * 1.05 + 0.5, 0, 1)                    # 对比
    a = np.clip(lum + (a - lum) * 1.06, 0, 1)                    # 饱和

    # 左暗角 0.48，跨度 0.42，压住白墙给标题托底
    x = np.arange(W, dtype=np.float32) / W
    t = np.clip(1.0 - x / 0.42, 0, 1) ** 1.35
    alpha = (t * 0.48)[None, :, None]
    a = a * (1 - alpha)

    Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8)).save(
        OUT, quality=93, optimize=True, subsampling=1)
    print("banner ->", (W, H), "subject at x =", W - SUB_W)


if __name__ == "__main__":
    main()
