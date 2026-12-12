#!/usr/bin/env python3
"""
封面关键区域 HEX 采样（纯 PIL，无第三方依赖）。

用法:
    python sample_color.py <图片路径> [--regions regions.json]

默认对下方 REGIONS 中的归一化区域 (cx, cy, w, h，0-1000) 采样，
输出每区域的暗部 / 中位 / 亮部 / 高饱和典型色 HEX。
需要自定义采样点时，编辑 REGIONS 或传入同结构 JSON 文件。
"""

import sys
import json
import colorsys
from pathlib import Path
from PIL import Image

# 归一化坐标：中心X 中心Y 宽 高（0-1000）。按参考图实际情况增删。
DEFAULT_REGIONS = {
    "幕A背景冷墙": (150, 200, 260, 240),
    "撕纸白纸芯": (500, 500, 110, 500),
    "主标题黑字": (660, 300, 220, 180),
    "副标题强调字": (300, 720, 240, 220),
    "幕A主角服装": (220, 520, 180, 300),
    "幕A搭档服装": (430, 520, 170, 300),
    "幕B主角服装": (640, 720, 200, 280),
    "幕B配角服装": (800, 720, 200, 280),
    "幕B暖光氛围": (790, 430, 220, 260),
    "核心道具": (300, 640, 180, 120),
    "前景地面": (300, 900, 300, 90),
}


def hexc(rgb):
    return "#%02X%02X%02X" % rgb


def sample_region(px, W, H, box):
    cx, cy, w, h = box
    x0 = max(0, int((cx - w / 2) / 1000 * W))
    x1 = min(W, int((cx + w / 2) / 1000 * W))
    y0 = max(0, int((cy - h / 2) / 1000 * H))
    y1 = min(H, int((cy + h / 2) / 1000 * H))
    pix = []
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            r, g, b = px[x, y]
            _, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            pix.append((r, g, b, ss, vv))
    if not pix:
        return None
    pix.sort(key=lambda t: (t[0] + t[1] + t[2]) / 3)
    dark = pix[len(pix) // 10]
    med = pix[len(pix) // 2]
    bright = pix[len(pix) * 9 // 10]
    sat = [t for t in pix if t[3] > 0.25]
    sat.sort(key=lambda t: t[4])
    satmed = sat[len(sat) // 2] if sat else med
    return {
        "暗部": hexc(dark[:3]),
        "中位": hexc(med[:3]),
        "亮部": hexc(bright[:3]),
        "高饱和": hexc(satmed[:3]),
    }


def main():
    if len(sys.argv) < 2:
        print("用法: python sample_color.py <图片路径> [--regions regions.json]")
        sys.exit(1)
    img_path = sys.argv[1]
    regions = DEFAULT_REGIONS
    if "--regions" in sys.argv:
        idx = sys.argv.index("--regions")
        regions = json.loads(Path(sys.argv[idx + 1]).read_text(encoding="utf-8"))

    im = Image.open(img_path).convert("RGB")
    W, H = im.size
    px = im.load()
    print(f"画布 {W}x{H}")
    for name, box in regions.items():
        res = sample_region(px, W, H, box)
        if res is None:
            print(f"{name}: 区域越界为空")
        else:
            print(f"{name}: 暗={res['暗部']} 中={res['中位']} 亮={res['亮部']} 饱和={res['高饱和']}")


if __name__ == "__main__":
    main()
