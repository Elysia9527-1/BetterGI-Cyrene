# -*- coding: utf-8 -*-
"""昔涟版软件图标：壁纸里裁贴头照，乘一层淡紫底，做成圆角方图标 + 多尺寸 ico。

为什么这么处理：
- 源图只有 160x160 的有效像素，放大靠 UnsharpMask 找回线条
- 原图背景是游戏里的白墙，直接当图标会"糊成一团白"，
  所以整块乘一层淡紫 (236,222,243)：白墙变成统一底色，粉发与深紫衣领反而更跳
- 圆角 22.5% 接近 macOS squircle，256 以内的尺寸都能认
"""
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SRC = r"C:\Users\Administrator\.dsh\attachments\v1\objects\75\758121e7d93625908e69169f65c5194ac6943db7af05900f32baa115bb72d968"
BOX = (664, 524, 824, 684)              # 贴头照，160x160
OUT_DIR = r"E:\bgi-src\BetterGenshinImpact\Resources\Images"
SIZE = 512
TINT = (236, 222, 243)                   # 淡紫底
ICO_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def build() -> Image.Image:
    im = Image.open(SRC).convert("RGB").crop(BOX)
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.8, percent=140, threshold=2))
    im = ImageChops.multiply(im, Image.new("RGB", im.size, TINT))
    return im


def rounded(im: Image.Image, radius_ratio: float = 0.225) -> Image.Image:
    size = im.size[0]
    r = int(size * radius_ratio)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=r, fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def main():
    icon = rounded(build())
    icon.save(f"{OUT_DIR}\\logo.png")
    print("logo.png ->", icon.size)

    icon.resize((256, 256), Image.LANCZOS).save(
        f"{OUT_DIR}\\logo.ico", format="ICO", sizes=ICO_SIZES)
    print("logo.ico ->", [s[0] for s in ICO_SIZES])


if __name__ == "__main__":
    main()
