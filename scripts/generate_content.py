#!/usr/bin/env python3
"""
内容生成模块 - 根据热点话题生成小红书笔记和百家号文章
"""

import json
import os
from datetime import datetime
from pathlib import Path


def load_hotspots(filepath: str) -> dict:
    """读取热点数据"""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_xiaohongshu_note(hotspot: dict) -> dict:
    """
    生成小红书笔记内容（纯文本格式，手动发布时直接复制）
    实际使用时这里会调用 Claude API，现在先用模板生成基础结构
    """
    title = hotspot["title"]
    platform = hotspot["platform"]

    # 构建小红书笔记结构
    note = {
        "platform": "小红书",
        "hotspot_title": title,
        "hotspot_platform": platform,
        "generated_at": datetime.now().isoformat(),
        "title_options": [],  # 待 AI 填充
        "content": "",  # 待 AI 填充
        "tags": [],  # 待 AI 填充
        "cover_text": "",  # 待 AI 填充
        "notes_for_human": "",  # 待 AI 填充
    }
    return note


def generate_baijiahao_article(hotspot: dict) -> dict:
    """
    生成百家号文章内容
    """
    title = hotspot["title"]
    platform = hotspot["platform"]

    article = {
        "platform": "百家号",
        "hotspot_title": title,
        "hotspot_platform": platform,
        "generated_at": datetime.now().isoformat(),
        "title_options": [],  # 待 AI 填充
        "content": "",  # 待 AI 填充
        "tags": [],  # 待 AI 填充
        "image_suggestions": [],  # 待 AI 填充
        "category": "职场",  # 百家号分类
        "notes_for_human": "",  # 待 AI 填充
    }
    return article


def create_content_batch(hotspots_data: dict) -> dict:
    """为每个热点生成完整的内容包"""
    topics = hotspots_data.get("top_topics", [])

    batch = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "fetch_time": hotspots_data.get("fetch_time", ""),
        "total_topics": len(topics),
        "contents": []
    }

    for i, topic in enumerate(topics, 1):
        content_package = {
            "index": i,
            "topic": topic,
            "xiaohongshu": generate_xiaohongshu_note(topic),
            "baijiahao": generate_baijiahao_article(topic),
        }
        batch["contents"].append(content_package)

    return batch


def save_batch(batch: dict, output_dir: str):
    """保存内容批次到文件"""
    os.makedirs(output_dir, exist_ok=True)
    date_str = batch["date"]
    filepath = os.path.join(output_dir, f"content_batch_{date_str}.json")

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)

    print(f"内容批次已保存: {filepath}")
    return filepath


def format_for_human_readable(batch: dict) -> str:
    """生成人类可读的 Markdown 格式内容，方便复制发布"""
    lines = []
    lines.append(f"# 每日内容发布包 - {batch['date']}\n")
    lines.append(f"> 热点抓取时间: {batch['fetch_time']}\n")
    lines.append("---\n")

    for pkg in batch["contents"]:
        topic = pkg["topic"]
        lines.append(f"\n## 话题 {pkg['index']}: {topic['title']}\n")
        lines.append(f"- 来源平台: {topic['platform']}")
        lines.append(f"- 热度: {topic['hot']}")
        lines.append(f"- 相关链接: {topic['url']}\n")

        # 小红书部分
        xhs = pkg["xiaohongshu"]
        lines.append("### 小红书笔记\n")
        lines.append(f"**标题选项:** (请从以下选一个)\n")
        for j, t in enumerate(xhs.get("title_options", []), 1):
            lines.append(f"{j}. {t}")
        lines.append(f"\n**正文:**\n```\n{xhs.get('content', '（待AI生成）')}\n```\n")
        lines.append(f"**标签:** {', '.join(xhs.get('tags', []))}\n")
        lines.append(f"**封面文案:** {xhs.get('cover_text', '（待AI生成）')}\n")

        # 百家号部分
        bjh = pkg["baijiahao"]
        lines.append("### 百家号文章\n")
        lines.append(f"**标题选项:**\n")
        for j, t in enumerate(bjh.get("title_options", []), 1):
            lines.append(f"{j}. {t}")
        lines.append(f"\n**正文:**\n```\n{bjh.get('content', '（待AI生成）')}\n```\n")
        lines.append(f"**标签:** {', '.join(bjh.get('tags', []))}\n")
        lines.append(f"**配图建议:** {', '.join(bjh.get('image_suggestions', []))}\n")

        lines.append("---\n")

    return "\n".join(lines)


def save_human_readable(batch: dict, output_dir: str):
    """保存人类可读的 Markdown 文件"""
    os.makedirs(output_dir, exist_ok=True)
    date_str = batch["date"]
    filepath = os.path.join(output_dir, f"发布包_{date_str}.md")

    content = format_for_human_readable(batch)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"发布包已生成: {filepath}")
    return filepath


if __name__ == "__main__":
    # 测试: 读取今日热点并生成内容框架
    today = datetime.now().strftime("%Y%m%d")
    hotspots_file = os.path.join(os.path.dirname(__file__), "..", "output", f"hotspots_{today}.json")

    if os.path.exists(hotspots_file):
        data = load_hotspots(hotspots_file)
        batch = create_content_batch(data)
        output_dir = os.path.join(os.path.dirname(__file__), "..", "output", batch["date"])
        save_batch(batch, output_dir)
        save_human_readable(batch, output_dir)
    else:
        print(f"热点文件不存在: {hotspots_file}")
        print("请先运行 fetch_hotspots.py 抓取热点")
