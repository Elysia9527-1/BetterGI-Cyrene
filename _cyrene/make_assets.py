# -*- coding: utf-8 -*-
"""昔涟皮肤资源生成器：logo / ico / banner / 主窗口背景。

风格取自「往昔的涟漪」：深紫夜空底、粉紫渐变涟漪、四芒星与漂浮微光。
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(OUT, "out")
os.makedirs(IMG_DIR, exist_ok=True)
random.seed(3095)

INK = (18, 12, 26)            # 夜空底
DEEP = (42, 27, 51)           # 内层底色
PINK = (245, 168, 201)
ROSE = (224, 113, 155)
LAVENDER = (183, 156, 255)
ICE = (214, 236, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def radial_bg(size, inner=DEEP, outer=INK, cx=0.5, cy=0.42, radius=0.78):
    """径向渐变背景。"""
    w, h = size
    img = Image.new("RGB", size, outer)
    px = img.load()
    cx_px, cy_px = cx * w, cy * h
    max_d = math.hypot(w, h) * radius
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx_px, y - cy_px) / max_d
            t = min(1.0, d)
            t = t * t * (3 - 2 * t)  # 平滑
            px[x, y] = lerp(inner, outer, t)
    return img


def ripple_layer(size, cx, cy, base_r, count, squash=0.42, width=6,
                 color_a=PINK, color_b=LAVENDER, alpha=90, start_angle=-0.35, sweep=4.35):
    """一层涟漪：由多条同心弧组成，颜色沿弧长渐变。"""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(count):
        r = base_r + i * (base_r * 0.19)
        a = int(alpha * (1 - i / (count + 1.0)) ** 1.4)
        if a <= 2:
            continue
        steps = 220
        pts = []
        for s in range(steps + 1):
            ang = start_angle + sweep * s / steps
            x = cx + r * math.cos(ang)
            y = cy + r * math.sin(ang) * squash
            pts.append((x, y))
        for s in range(len(pts) - 1):
            t = s / max(1, len(pts) - 1)
            col = lerp(color_a, color_b, t) + (a,)
            wstep = max(1, int(width * (0.35 + 0.65 * math.sin(math.pi * t))))
            d.line([pts[s], pts[s + 1]], fill=col, width=wstep, joint="curve")
    return layer


def glow(size, center, radius, color, strength=120):
    """柔光斑。"""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 26
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(strength * (1 - i / steps) ** 2)
        d.ellipse([center[0] - r, center[1] - r * 0.92, center[0] + r, center[1] + r * 0.92],
                  fill=color + (a,))
    return layer.filter(ImageFilter.GaussianBlur(radius * 0.05))


def star(d, center, r, color, alpha=255):
    """四芒星。"""
    cx, cy = center
    long_r = r
    short_r = r * 0.30
    poly = []
    for k in range(4):
        ang = math.pi / 2 * k
        poly.append((cx + long_r * math.cos(ang), cy + long_r * math.sin(ang)))
        ang2 = ang + math.pi / 4
        poly.append((cx + short_r * math.cos(ang2), cy + short_r * math.sin(ang2)))
    d.polygon(poly, fill=color + (alpha,))


def sparks(size, n, avoid_center=None, avoid_r=0):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w, h = size
    for _ in range(n):
        x = random.uniform(0, w)
        y = random.uniform(0, h)
        if avoid_center and math.hypot(x - avoid_center[0], y - avoid_center[1]) < avoid_r:
            continue
        r = random.uniform(0.6, 2.4)
        a = random.randint(40, 190)
        col = random.choice([PINK, LAVENDER, ICE, (255, 255, 255)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    return layer.filter(ImageFilter.GaussianBlur(0.6))


def rounded_mask(size, radius_ratio=0.22):
    w, h = size
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(w * radius_ratio), fill=255)
    return mask


def make_logo(px=1024):
    size = (px, px)
    bg = radial_bg(size, inner=(72, 40, 84), outer=(19, 12, 27), cy=0.45, radius=0.78).convert("RGBA")

    # 涟漪集中在左上，给右下留出实例角标位置
    cx, cy = px * 0.44, px * 0.44
    ripples = Image.new("RGBA", size, (0, 0, 0, 0))
    ripples = Image.alpha_composite(ripples, ripple_layer(size, cx, cy, px * 0.10, 7,
                                                          squash=0.40, width=int(px * 0.014),
                                                          alpha=205, start_angle=-0.5, sweep=4.6))
    ripples = Image.alpha_composite(ripples, ripple_layer(size, cx, cy, px * 0.26, 5,
                                                          squash=0.40, width=int(px * 0.009),
                                                          alpha=110, start_angle=-0.2, sweep=4.9))
    ripples = ripples.filter(ImageFilter.GaussianBlur(px * 0.006))
    img = Image.alpha_composite(bg, ripples)
    img = Image.alpha_composite(img, glow(size, (cx, cy), px * 0.33, PINK, 150))
    img = Image.alpha_composite(img, glow(size, (cx * 0.55, cy * 0.45), px * 0.22, LAVENDER, 70))

    # 中央四芒星 + 光晕
    halo = Image.new("RGBA", size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for i in range(18, 0, -1):
        r = px * 0.16 * i / 18
        hd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 235, 246, int(10 * (1 - i / 18) ** 1.2)))
    img = Image.alpha_composite(img, halo.filter(ImageFilter.GaussianBlur(px * 0.02)))

    star_layer = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(star_layer)
    star(sd, (cx, cy), px * 0.125, (255, 255, 255), 255)
    star(sd, (cx, cy), px * 0.058, PINK, 255)
    img = Image.alpha_composite(img, star_layer.filter(ImageFilter.GaussianBlur(px * 0.0015)))

    # 小星与微光
    img = Image.alpha_composite(img, sparks(size, 210, avoid_center=(cx, cy), avoid_r=px * 0.16))

    # 外圈柔光边
    ring = Image.new("RGBA", size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([px * 0.055, px * 0.055, px * 0.945, px * 0.945], outline=PINK + (62,), width=int(px * 0.008))
    img = Image.alpha_composite(img, ring.filter(ImageFilter.GaussianBlur(px * 0.006)))

    img = img.convert("RGB")
    img.putalpha(rounded_mask(size, 0.235))
    return img


def make_banner(w=2538, h=1157):
    size = (w, h)
    bg = radial_bg(size, inner=(64, 33, 62), outer=(13, 9, 19), cx=0.32, cy=0.5, radius=0.95).convert("RGBA")

    # 右侧平滑压暗以承载文字（numpy 逐列 alpha，避免硬边）
    import numpy as np
    xs = np.arange(w, dtype=np.float32) / w
    alpha = np.clip((xs - 0.42) / 0.58, 0, 1) ** 1.7 * 150
    alpha = np.repeat(alpha[None, :], h, axis=0)
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[..., 0] = 8
    layer[..., 1] = 6
    layer[..., 2] = 12
    layer[..., 3] = alpha.astype(np.uint8)
    vign = Image.fromarray(layer, "RGBA")
    bg = Image.alpha_composite(bg, vign.filter(ImageFilter.GaussianBlur(30)))

    ripples = Image.new("RGBA", size, (0, 0, 0, 0))
    ripples = Image.alpha_composite(ripples, ripple_layer(size, w * 0.30, h * 0.52, h * 0.08, 7,
                                                          squash=0.36, width=int(h * 0.009),
                                                          alpha=150, start_angle=-0.9, sweep=5.0))
    ripples = Image.alpha_composite(ripples, ripple_layer(size, w * 0.30, h * 0.52, h * 0.24, 5,
                                                          squash=0.36, width=int(h * 0.006),
                                                          alpha=80, start_angle=-0.7, sweep=5.3))
    ripples = Image.alpha_composite(ripples, ripple_layer(size, w * 0.78, h * 1.05, h * 0.18, 4,
                                                          squash=0.42, width=int(h * 0.005),
                                                          alpha=52, start_angle=-1.2, sweep=3.6))
    img = Image.alpha_composite(bg, ripples)

    img = Image.alpha_composite(img, glow(size, (w * 0.30, h * 0.50), h * 0.42, PINK, 105))
    img = Image.alpha_composite(img, glow(size, (w * 0.62, h * 0.18), h * 0.28, LAVENDER, 60))

    star_layer = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(star_layer)
    star(sd, (w * 0.30, h * 0.50), h * 0.075, (255, 255, 255), 235)
    star(sd, (w * 0.30, h * 0.50), h * 0.032, PINK, 255)
    star(sd, (w * 0.19, h * 0.20), h * 0.020, LAVENDER, 180)
    star(sd, (w * 0.45, h * 0.78), h * 0.016, ICE, 150)
    img = Image.alpha_composite(img, star_layer)

    img = Image.alpha_composite(img, sparks(size, 760, avoid_center=(w * 0.30, h * 0.50), avoid_r=h * 0.12))
    return img.convert("RGB")


def main():
    logo_1024 = make_logo(1024)
    logo_400 = logo_1024.resize((400, 400), Image.LANCZOS)
    logo_400.save(os.path.join(IMG_DIR, "logo.png"))

    # 多尺寸 ico
    ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    logo_1024.save(os.path.join(IMG_DIR, "logo.ico"), format="ICO", sizes=ico_sizes)

    banner = make_banner()
    banner.save(os.path.join(IMG_DIR, "banner.jpg"), quality=92, optimize=True, progressive=True)

    # 主窗口背景（竖屏友好，模糊加重）
    bg = make_banner(1920, 1200).filter(ImageFilter.GaussianBlur(6))
    bg.save(os.path.join(IMG_DIR, "main-background.jpg"), quality=90, optimize=True)

    # 预览拼图
    prev = Image.new("RGB", (1200, 760), (10, 8, 14))
    prev.paste(logo_400, (40, 40))
    b = banner.copy()
    b.thumbnail((700, 700), Image.LANCZOS)
    prev.paste(b, (470, 40))
    prev.save(os.path.join(IMG_DIR, "preview.png"))
    print("OK ->", IMG_DIR)


if __name__ == "__main__":
    main()
