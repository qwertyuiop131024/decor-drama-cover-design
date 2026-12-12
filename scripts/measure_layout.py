#!/usr/bin/env python3
"""
封面标题版式实测（纯 PIL，无第三方依赖）。

用法:
    python measure_layout.py <图片路径>

检测主标题黑字段与副标题强调字段的行带、字高、左右/上下边距、纵向占比。
掩膜规则：黑字（三通道均暗）；强调暖金字（R 高、G 中、B 低）。
斜排文字沿撕纸带分布，纵向跨度会被斜向拉长；输出极值后需结合目视标定纸边内距。
"""

import sys
from PIL import Image


def is_black(r, g, b):
    return r < 60 and g < 60 and b < 60 and max(r, g, b) - min(r, g, b) < 25


def is_gold(r, g, b):
    return r > 150 and 85 < g < 175 and b < 80 and r > g > b


def row_bands(px, W, y_start, y_end, fn, row_thresh=0.04):
    rows = []
    for y in range(y_start, y_end):
        c = sum(1 for x in range(W) if fn(*px[x, y]))
        rows.append(c)
    bands, inb, start = [], False, 0
    for i, v in enumerate(rows):
        y = y_start + i
        if v > W * row_thresh and not inb:
            start, inb = y, True
        elif v <= W * row_thresh and inb:
            bands.append((start, y))
            inb = False
    if inb:
        bands.append((start, y_end))
    return bands


def col_bounds(px, W, y0, y1, fn, col_thresh=0.08):
    hit = [0] * W
    for y in range(y0, y1):
        for x in range(W):
            if fn(*px[x, y]):
                hit[x] += 1
    xs = [x for x, v in enumerate(hit) if v > (y1 - y0) * col_thresh]
    return (min(xs), max(xs)) if xs else None


def report(px, W, H, fn, label, y_lo, y_hi):
    bands = row_bands(px, W, y_lo, y_hi, fn)
    if not bands:
        print(f"{label}: 未检测到文字行带")
        return
    total_top = min(b[0] for b in bands)
    total_bot = max(b[1] for b in bands)
    h = total_bot - total_top
    print(f"{label}: 纵向 {total_top}-{total_bot}px, 字带高 {h}px (占画面高 {h / H * 100:.1f}%)")
    cb = col_bounds(px, W, total_top, total_bot, fn)
    if cb:
        print(f"  左边距 {cb[0]}px ({cb[0] / W * 100:.1f}%宽), "
              f"右边距 {W - cb[1]}px ({(W - cb[1]) / W * 100:.1f}%宽)")
    print(f"  上边距 {total_top}px ({total_top / H * 100:.1f}%高), "
          f"下边距 {H - total_bot}px ({(H - total_bot) / H * 100:.1f}%高)")


def main():
    if len(sys.argv) < 2:
        print("用法: python measure_layout.py <图片路径>")
        sys.exit(1)
    im = Image.open(sys.argv[1]).convert("RGB")
    W, H = im.size
    px = im.load()
    print(f"画布 {W}x{H}")

    # 黑字段多在右上半幅，强调字段多在左下半幅；全图扫一遍再分区报
    report(px, W, H, is_black, "主标题黑字段", 0, int(H * 0.55))
    report(px, W, H, is_gold, "副标题强调字段", int(H * 0.45), H)

    print("\n提示：斜排文字边距受撕纸带位置影响，纸边内距约字宽 8%-10%，最外笔画距画面边缘 ≥5%。")


if __name__ == "__main__":
    main()
