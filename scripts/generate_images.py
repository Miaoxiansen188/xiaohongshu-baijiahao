#!/usr/bin/env python3
"""
封面图生成模块 - 对标平台爆款规范
小红书: 3:4 大字报风格 (主标题≤14字, ≥80pt, 高对比度白字)
百家号: 16:9 商务杂志风 (左侧标题+右侧真图)
底图: Picsum 免费真实摄影
"""

import json
import os
import sys
import requests
from datetime import datetime
from pathlib import Path
from io import BytesIO

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PIL import Image, ImageDraw, ImageFont

# --- 画布尺寸 ---
XHS_W, XHS_H = 1080, 1440   # 小红书 3:4 竖版
BJH_W, BJH_H = 1920, 1080   # 百家号 16:9 横版

PICSUM_URL = "https://picsum.photos"

# --- 字体缓存 ---
_font_cache = {}


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]
    fonts = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    for fp in fonts:
        if os.path.exists(fp):
            try:
                f = ImageFont.truetype(fp, size)
                _font_cache[key] = f
                return f
            except Exception:
                continue
    _font_cache[key] = ImageFont.load_default()
    return _font_cache[key]


def _fetch_photo(w: int, h: int, keywords: str = "") -> Image.Image:
    """从 Picsum 获取真实摄影图"""
    try:
        url = f"{PICSUM_URL}/{w}/{h}"
        if keywords:
            url += f"?{keywords}"
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        return Image.open(BytesIO(resp.content)).convert("RGBA")
    except Exception:
        # fallback: 纯色渐变背景
        img = Image.new("RGBA", (w, h), (30, 35, 50))
        draw = ImageDraw.Draw(img)
        for i in range(h):
            r = 30 + int((35 - 30) * i / h)
            g = 35 + int((50 - 35) * i / h)
            b = 50 + int((90 - 50) * i / h)
            draw.line([(0, i), (w, i)], fill=(r, g, b))
        return img


# ============================================
#  小红书封面：大字报风格 (3:4)
#  设计原则：
#   - 主标题 ≤14 字，白字高对比度
#   - 顶部红色标签
#   - 大字居中，字体 ≥80pt
#   - 底图真照片 + 强渐变遮罩
# ============================================

def generate_xiaohongshu_cover(cover_text: str, topic_title: str) -> bytes | None:
    try:
        img = _fetch_photo(XHS_W, XHS_H, "office,work,city,business")
    except Exception:
        return None

    # ── 遮罩：上下深中间浅，保证大字清晰 ──
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    # 顶部遮罩 (0→180px)
    for i in range(180):
        a = int(160 * (1 - i / 180))
        odraw.rectangle([(0, i), (XHS_W, i)], fill=(0, 0, 0, a))

    # 底部遮罩 (下半部分渐变)
    bh = XHS_H // 2 + 100
    for i in range(bh):
        a = int(200 * (i / bh))
        odraw.rectangle([(0, XHS_H - bh + i), (XHS_W, XHS_H)], fill=(0, 0, 0, a))

    # 全图再加一层均匀暗色滤镜 (加深底图，让白字更突出)
    odraw.rectangle([(0, 0), (XHS_W, XHS_H)], fill=(0, 0, 0, 60))

    img = Image.alpha_composite(img, overlay)

    draw = ImageDraw.Draw(img)

    # ── 顶部红色圆角标签 ──
    tag = "职场真相"
    tag_font = _font(36, bold=True)
    tbox = draw.textbbox((0, 0), tag, font=tag_font)
    tw, th = tbox[2] - tbox[0], tbox[3] - tbox[1]
    px, py = 30, 20
    tag_x, tag_y = 60, 80
    draw.rounded_rectangle(
        [(tag_x, tag_y), (tag_x + tw + px * 2, tag_y + th + py * 2)],
        radius=th // 2 + py,
        fill=(255, 60, 60, 240),
    )
    draw.text((tag_x + px, tag_y + py), tag, font=tag_font, fill=(255, 255, 255))

    # ── 核心大字标题 ──
    # 取 cover_text，控制在 14 字以内
    main_text = cover_text.strip() if cover_text else topic_title.strip()
    if len(main_text) > 14:
        # 找标点断开
        for p in "，。！？；、":
            idx = main_text.rfind(p, 0, 14)
            if idx > 6:
                main_text = main_text[:idx]
                break
        else:
            main_text = main_text[:14]

    # 自动分行：每行最多 8 个字
    lines = []
    remaining = main_text
    while remaining:
        if len(remaining) <= 8:
            lines.append(remaining)
            break
        cut = 8
        for p in "，。！？；、 ":
            idx = remaining.rfind(p, 0, cut)
            if idx > 4:
                cut = idx + 1
                break
        lines.append(remaining[:cut].rstrip("，。！？；、 "))
        remaining = remaining[cut:].lstrip("，。！？；、 ")
    lines = lines[:3]  # 最多 3 行

    title_font = _font(100, bold=True)

    # 计算总文本高度
    line_heights = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        line_heights.append(bbox[3] - bbox[1])
    total_h = sum(line_heights) + (len(lines) - 1) * 24

    # 居中偏上 (黄金分割点附近)
    start_y = (XHS_H - total_h) // 2 - 80

    y = start_y
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x = (XHS_W - tw) // 2
        # 阴影
        draw.text((x + 4, y + 4), line, font=title_font, fill=(0, 0, 0, 100))
        # 白字
        draw.text((x, y), line, font=title_font, fill=(255, 255, 255))
        y += th + 24

    # ── 底部副标题 (话题来源) ──
    sub_font = _font(32)
    sub = topic_title[:38]
    sbox = draw.textbbox((0, 0), sub, font=sub_font)
    sw = sbox[2] - sbox[0]
    draw.text(
        ((XHS_W - sw) // 2, XHS_H - 160),
        sub,
        font=sub_font,
        fill=(180, 180, 180),
    )

    # 底部装饰红点
    draw.ellipse([(XHS_W // 2 - 6, XHS_H - 90), (XHS_W // 2 + 6, XHS_H - 78)], fill=(255, 60, 60))

    img = img.convert("RGB")
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


# ============================================
#  百家号配图：商务杂志风 (16:9)
#  设计原则：
#   - 左侧 45% 深色遮罩区 + 标题文字
#   - 右侧 55% 真图露出
#   - 标题 1-2 行，48pt
#   - 蓝色系装饰，专业感
#   - 左上角分类标签
# ============================================

def generate_baijiahao_cover(topic_title: str) -> bytes | None:
    try:
        img = _fetch_photo(BJH_W, BJH_H, "office,business,workspace,technology")
    except Exception:
        return None

    # ── 左侧遮罩 (文字区) ──
    split_x = int(BJH_W * 0.42)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    # 左侧深色区域
    odraw.rectangle([(0, 0), (split_x, BJH_H)], fill=(15, 20, 35, 220))

    # 从左到右的渐变过渡带
    fade_w = 200
    for i in range(fade_w):
        a = int(220 * (1 - i / fade_w))
        odraw.rectangle(
            [(split_x - fade_w + i, 0), (split_x - fade_w + i + 1, BJH_H)],
            fill=(15, 20, 35, a),
        )

    # 右侧轻暗角
    for i in range(80):
        a = int(40 * (1 - i / 80))
        odraw.rectangle([(BJH_W - 80 + i, 0), (BJH_W - 80 + i + 1, BJH_H)], fill=(0, 0, 0, a))

    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    # ── 左上蓝色分类标签 ──
    tag = "深度职场"
    tag_font = _font(28, bold=True)
    tbox = draw.textbbox((0, 0), tag, font=tag_font)
    tw, th = tbox[2] - tbox[0], tbox[3] - tbox[1]
    px, py = 22, 14
    draw.rounded_rectangle(
        [(65, 65), (65 + tw + px * 2, 65 + th + py * 2)],
        radius=th // 2 + py,
        fill=(45, 120, 220, 235),
    )
    draw.text((65 + px, 65 + py), tag, font=tag_font, fill=(255, 255, 255))

    # ── 左侧标题文字 ──
    # 控制在 16 字/行，最多 2 行
    text = topic_title.strip()
    if len(text) > 32:
        text = text[:32]
    lines = []
    remaining = text
    while remaining and len(lines) < 2:
        if len(remaining) <= 16:
            lines.append(remaining)
            break
        cut = 16
        for p in "，。！？；、 ":
            idx = remaining.rfind(p, 0, cut)
            if idx > 8:
                cut = idx + 1
                break
        lines.append(remaining[:cut].rstrip("，。！？；、 "))
        remaining = remaining[cut:].lstrip("，。！？；、 ")
    if remaining and len(lines) < 2:
        lines.append(remaining[:16])

    title_font = _font(52, bold=True)

    line_heights = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        line_heights.append(bbox[3] - bbox[1])
    total_h = sum(line_heights) + (len(lines) - 1) * 20

    y = (BJH_H - total_h) // 2 - 20
    left_margin = 80
    max_text_w = split_x - 160

    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

        # 如果超宽，缩小字号
        used_font = title_font
        if tw > max_text_w:
            used_font = _font(42, bold=True)
            bbox = draw.textbbox((0, 0), line, font=used_font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

        # 阴影 + 白字
        draw.text((left_margin + 3, y + 3), line, font=used_font, fill=(0, 0, 0, 80))
        draw.text((left_margin, y), line, font=used_font, fill=(255, 255, 255))
        y += th + 20

    # ── 左侧底部蓝色装饰线 ──
    draw.line([(left_margin, BJH_H - 100), (left_margin + 180, BJH_H - 100)], fill=(45, 120, 220), width=4)

    # ── 右侧底部水印文字 ──
    watermark_font = _font(22)
    wm = "AI · 职场深度观察"
    wbox = draw.textbbox((0, 0), wm, font=watermark_font)
    ww = wbox[2] - wbox[0]
    draw.text(
        (BJH_W - ww - 60, BJH_H - 60),
        wm,
        font=watermark_font,
        fill=(255, 255, 255, 100),
    )

    img = img.convert("RGB")
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


# ============================================
# 批次处理（对外接口与旧版兼容）
# ============================================

def generate_for_batch(batch_file: str, output_dir: str) -> dict:
    with open(batch_file, "r", encoding="utf-8") as f:
        batch = json.load(f)

    img_dir = os.path.join(output_dir, "images")
    os.makedirs(img_dir, exist_ok=True)

    existing = set()
    if os.path.exists(img_dir):
        for fn in os.listdir(img_dir):
            if fn.endswith((".png", ".jpg")):
                existing.add(fn)

    results = {"xhs_images": [], "bjh_images": []}

    for pkg in batch.get("contents", []):
        idx = pkg["index"]
        topic = pkg["topic"]
        xhs = pkg.get("xiaohongshu", {})
        bjh = pkg.get("baijiahao", {})

        # ── 小红书封面 ──
        cover_text = xhs.get("cover_text", "")
        title_options = xhs.get("title_options", [])
        best_title = title_options[0] if title_options else topic["title"]

        matched = [f for f in existing if f.startswith(f"xhs_{idx}_")]
        if matched:
            print(f"\n[{idx}] 小红书封面已存在，跳过")
            results["xhs_images"].append({"index": idx, "file": matched[0]})
        else:
            print(f"\n[{idx}] 小红书: {best_title[:40]}...")
            data = generate_xiaohongshu_cover(cover_text, best_title)
            if data:
                fn = f"xhs_{idx}_{datetime.now().strftime('%H%M%S')}.jpg"
                fp = os.path.join(img_dir, fn)
                with open(fp, "wb") as f:
                    f.write(data)
                print(f"  已保存: {fn} ({len(data)//1024}KB)")
                existing.add(fn)
                results["xhs_images"].append({"index": idx, "file": fn})
            else:
                results["xhs_images"].append({"index": idx, "file": None})

        # ── 百家号配图 ──
        bjh_titles = bjh.get("title_options", [])
        bjh_title = bjh_titles[0] if bjh_titles else topic["title"]

        matched = [f for f in existing if f.startswith(f"bjh_{idx}_")]
        if matched:
            print(f"[{idx}] 百家号配图已存在，跳过")
            results["bjh_images"].append({"index": idx, "file": matched[0]})
        else:
            print(f"[{idx}] 百家号: {bjh_title[:40]}...")
            data = generate_baijiahao_cover(bjh_title)
            if data:
                fn = f"bjh_{idx}_{datetime.now().strftime('%H%M%S')}.jpg"
                fp = os.path.join(img_dir, fn)
                with open(fp, "wb") as f:
                    f.write(data)
                print(f"  已保存: {fn} ({len(data)//1024}KB)")
                existing.add(fn)
                results["bjh_images"].append({"index": idx, "file": fn})
            else:
                results["bjh_images"].append({"index": idx, "file": None})

    mapping_file = os.path.join(img_dir, "image_mapping.json")
    with open(mapping_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    return results


def update_markdown_with_images(md_path: str, img_mapping: dict, img_dir: str):
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")
    new_lines = []
    cur = None

    for line in lines:
        new_lines.append(line)
        if line.startswith("## 话题 "):
            try:
                cur = int(line.split(":")[0].replace("## 话题 ", "").strip())
            except ValueError:
                cur = None

        if line.startswith("**封面文案:**") and cur:
            m = next((i for i in img_mapping.get("xhs_images", []) if i["index"] == cur), None)
            if m and m["file"]:
                new_lines.extend(["", "**封面图:**", f"![小红书封面](images/{m['file']})"])

        if line.startswith("**配图建议:**") and cur:
            m = next((i for i in img_mapping.get("bjh_images", []) if i["index"] == cur), None)
            if m and m["file"]:
                new_lines.extend(["", "**配图:**", f"![百家号配图](images/{m['file']})"])

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines))


if __name__ == "__main__":
    today = datetime.now().strftime("%Y-%m-%d")
    base = os.path.join(os.path.dirname(__file__), "..")
    batch_file = os.path.join(base, "output", today, f"content_batch_{today}.json")
    out_dir = os.path.join(base, "output", today)

    if len(sys.argv) > 1:
        batch_file = sys.argv[1]

    if not os.path.exists(batch_file):
        print(f"批次文件不存在: {batch_file}")
        sys.exit(1)

    print("=" * 60)
    print(" 封面图生成（爆款对标布局）")
    print("=" * 60)

    mapping = generate_for_batch(batch_file, out_dir)

    md_path = os.path.join(out_dir, f"发布包_{today}.md")
    if os.path.exists(md_path):
        update_markdown_with_images(md_path, mapping, os.path.join(out_dir, "images"))
        print(f"\n发布包已更新: {md_path}")

    print("\n" + "=" * 60)
    total = len(mapping["xhs_images"]) + len(mapping["bjh_images"])
    print(f" 完成！共 {total} 张封面图")
    print("=" * 60)
