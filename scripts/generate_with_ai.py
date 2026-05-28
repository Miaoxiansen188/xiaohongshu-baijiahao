#!/usr/bin/env python3
"""
AI 内容生成模块 - 调用 Claude API 生成完整可发布的内容
"""

import json
import os
from datetime import datetime
from pathlib import Path

try:
    import anthropic
except ImportError:
    print("请先安装 anthropic SDK: pip install anthropic")
    raise


def get_client():
    """创建 Claude API 客户端（使用用户的 Kimi API 配置）"""
    api_key = os.environ.get("ANTHROPIC_AUTH_TOKEN")
    base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.kimi.com/coding/")

    if not api_key:
        # 尝试从 settings.json 读取
        settings_path = Path.home() / ".claude" / "settings.json"
        if settings_path.exists():
            import json as _json
            with open(settings_path, "r", encoding="utf-8") as f:
                settings = _json.load(f)
            api_key = settings.get("env", {}).get("ANTHROPIC_AUTH_TOKEN")
            base_url = settings.get("env", {}).get("ANTHROPIC_BASE_URL", base_url)

    if not api_key:
        raise ValueError("未找到 ANTHROPIC_AUTH_TOKEN，请设置环境变量或在 .claude/settings.json 中配置")

    return anthropic.Anthropic(api_key=api_key, base_url=base_url)


def call_claude(prompt: str, max_tokens: int = 4000) -> str:
    """调用 Claude API"""
    client = get_client()
    try:
        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
            thinking={"type": "disabled"},
        )
        # response.content may contain ThinkingBlock, TextBlock etc.
        for block in response.content:
            if block.type == "text":
                return block.text
        return ""
    except Exception as e:
        print(f"API 调用失败: {e}")
        return f"[生成失败: {e}]"


# ===== 小红书内容生成提示词 =====
XIAOHONGSHU_PROMPT_TEMPLATE = """你是一位资深小红书职场博主，擅长追热点、写爆款笔记。请根据以下热点话题，生成一篇小红书职场笔记。

【热点话题】
标题: {title}
来源平台: {platform}

【要求】
1. 标题: 给出 3 个吸睛标题选项，风格要符合小红书（带 emoji、有悬念、有共鸣）
2. 正文: 300-500 字，口语化、有网感，适当分段，带 emoji
3. 标签: 给出 8-10 个精准标签
4. 封面文案: 给出 1 句适合放在封面上的大字文案
5. 笔记要自然关联到热点，但角度必须是"职场人视角"

【格式】
请严格按以下格式输出：

标题选项:
1. xxx
2. xxx
3. xxx

正文:
xxx

标签:
#xxx #xxx

封面文案:
xxx
"""


# ===== 百家号内容生成提示词 =====
BAIJIAHAO_PROMPT_TEMPLATE = """你是一位资深百家号职场领域作者，擅长写深度文章。请根据以下热点话题，生成一篇百家号文章。

【热点话题】
标题: {title}
来源平台: {platform}

【要求】
1. 标题: 给出 3 个适合百家号的标题选项（要有关键词、有信息量、适合搜索）
2. 正文: 1000-1500 字，结构清晰（开头引入热点+中间分析+结尾总结），语言专业但不晦涩
3. 标签: 给出 5-8 个百家号标签
4. 配图建议: 给出 3 个配图建议（描述画面内容）
5. 文章要自然关联热点，深度分析对职场人的启示

【格式】
请严格按以下格式输出：

标题选项:
1. xxx
2. xxx
3. xxx

正文:
xxx

标签:
xxx, xxx

配图建议:
1. xxx
2. xxx
3. xxx
"""


def generate_xiaohongshu_content(hotspot: dict) -> dict:
    """生成小红书笔记内容"""
    prompt = XIAOHONGSHU_PROMPT_TEMPLATE.format(
        title=hotspot["title"],
        platform=hotspot["platform"]
    )
    print(f"  正在生成小红书笔记: {hotspot['title'][:30]}...")
    result = call_claude(prompt, max_tokens=3000)

    # 解析返回内容
    content = {"raw": result}

    lines = result.split("\n")
    section = None
    title_options = []
    body_lines = []
    tags = []
    cover_text = ""

    for line in lines:
        stripped = line.strip()
        if stripped == "标题选项:":
            section = "titles"
            continue
        elif stripped == "正文:":
            section = "body"
            continue
        elif stripped == "标签:":
            section = "tags"
            continue
        elif stripped == "封面文案:":
            section = "cover"
            continue

        if section == "titles" and stripped.startswith(("1.", "2.", "3.")):
            title_options.append(stripped[2:].strip())
        elif section == "body":
            body_lines.append(line)
        elif section == "tags":
            if stripped.startswith("#"):
                tags.extend([t.strip() for t in stripped.split() if t.startswith("#")])
        elif section == "cover":
            if stripped and not cover_text:
                cover_text = stripped

    content["title_options"] = title_options
    content["content"] = "\n".join(body_lines).strip()
    content["tags"] = tags
    content["cover_text"] = cover_text

    return content


def generate_baijiahao_content(hotspot: dict) -> dict:
    """生成百家号文章内容"""
    prompt = BAIJIAHAO_PROMPT_TEMPLATE.format(
        title=hotspot["title"],
        platform=hotspot["platform"]
    )
    print(f"  正在生成百家号文章: {hotspot['title'][:30]}...")
    result = call_claude(prompt, max_tokens=4000)

    content = {"raw": result}

    lines = result.split("\n")
    section = None
    title_options = []
    body_lines = []
    tags = []
    image_suggestions = []

    for line in lines:
        stripped = line.strip()
        if stripped == "标题选项:":
            section = "titles"
            continue
        elif stripped == "正文:":
            section = "body"
            continue
        elif stripped == "标签:":
            section = "tags"
            continue
        elif stripped == "配图建议:":
            section = "images"
            continue

        if section == "titles" and stripped.startswith(("1.", "2.", "3.")):
            title_options.append(stripped[2:].strip())
        elif section == "body":
            body_lines.append(line)
        elif section == "tags":
            if stripped:
                tags = [t.strip() for t in stripped.replace("，", ",").split(",") if t.strip()]
        elif section == "images" and stripped.startswith(("1.", "2.", "3.")):
            image_suggestions.append(stripped[2:].strip())

    content["title_options"] = title_options
    content["content"] = "\n".join(body_lines).strip()
    content["tags"] = tags
    content["image_suggestions"] = image_suggestions

    return content


def generate_full_batch(hotspots_file: str) -> dict:
    """生成完整的内容批次"""
    with open(hotspots_file, "r", encoding="utf-8") as f:
        hotspots_data = json.load(f)

    topics = hotspots_data.get("top_topics", [])
    if not topics:
        print("没有可用热点，尝试从 all_raw 中选取...")
        all_raw = hotspots_data.get("all_raw", [])
        topics = [item for item in all_raw if item.get("score", 0) > 0][:5]

    batch = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "fetch_time": hotspots_data.get("fetch_time", ""),
        "total_topics": len(topics),
        "contents": []
    }

    print(f"\n开始生成 {len(topics)} 个话题的内容...")
    for i, topic in enumerate(topics, 1):
        print(f"\n[{i}/{len(topics)}] 处理话题: {topic['title']}")

        xhs = generate_xiaohongshu_content(topic)
        bjh = generate_baijiahao_content(topic)

        content_package = {
            "index": i,
            "topic": topic,
            "xiaohongshu": xhs,
            "baijiahao": bjh,
        }
        batch["contents"].append(content_package)

    return batch


def save_full_batch(batch: dict, output_dir: str):
    """保存完整内容批次"""
    os.makedirs(output_dir, exist_ok=True)
    date_str = batch["date"]

    # 保存 JSON
    json_path = os.path.join(output_dir, f"content_batch_{date_str}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)
    print(f"\nJSON 已保存: {json_path}")

    # 保存可读的 Markdown
    md_path = os.path.join(output_dir, f"发布包_{date_str}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(format_batch_md(batch))
    print(f"发布包已生成: {md_path}")

    return json_path, md_path


def format_batch_md(batch: dict) -> str:
    """格式化输出为 Markdown"""
    lines = []
    lines.append(f"# 每日内容发布包 - {batch['date']}")
    lines.append("")
    lines.append(f"> 热点抓取时间: {batch['fetch_time']}")
    lines.append(f"> 共生成 {batch['total_topics']} 组内容")
    lines.append("")
    lines.append("---")
    lines.append("")

    for pkg in batch["contents"]:
        topic = pkg["topic"]
        lines.append(f"## 话题 {pkg['index']}: {topic['title']}")
        lines.append("")
        lines.append(f"- 来源平台: {topic['platform']}")
        lines.append(f"- 热度: {topic['hot']}")
        lines.append("")

        # 小红书
        xhs = pkg["xiaohongshu"]
        lines.append("### 小红书笔记 ")
        lines.append("")
        lines.append("**推荐标题:**")
        for j, t in enumerate(xhs.get("title_options", []), 1):
            lines.append(f"{j}. {t}")
        lines.append("")
        lines.append("**正文:**")
        lines.append("")
        lines.append(xhs.get("content", ""))
        lines.append("")
        lines.append(f"**标签:** {' '.join(xhs.get('tags', []))}")
        lines.append("")
        lines.append(f"**封面文案:** {xhs.get('cover_text', '')}")
        lines.append("")

        # 百家号
        bjh = pkg["baijiahao"]
        lines.append("### 百家号文章 ")
        lines.append("")
        lines.append("**推荐标题:**")
        for j, t in enumerate(bjh.get("title_options", []), 1):
            lines.append(f"{j}. {t}")
        lines.append("")
        lines.append("**正文:**")
        lines.append("")
        lines.append(bjh.get("content", ""))
        lines.append("")
        lines.append(f"**标签:** {', '.join(bjh.get('tags', []))}")
        lines.append("")
        lines.append("**配图建议:**")
        for img in bjh.get("image_suggestions", []):
            lines.append(f"- {img}")
        lines.append("")
        lines.append("---")
        lines.append("")

    # 发布指南
    lines.append("## 发布指南")
    lines.append("")
    lines.append("### 小红书发布步骤:")
    lines.append("1. 打开小红书 APP → 点击底部 '+' → 选择'图文笔记'")
    lines.append("2. 上传封面图（可用 AI 生成或搜索相关图片）")
    lines.append("3. 粘贴标题和正文")
    lines.append("4. 添加标签（复制上面的标签即可）")
    lines.append("5. 选择话题（搜索相关职场话题）")
    lines.append("6. 发布")
    lines.append("")
    lines.append("### 百家号发布步骤:")
    lines.append("1. 打开百家号后台 (baijiahao.baidu.com)")
    lines.append("2. 点击'发布' → '图文'")
    lines.append("3. 粘贴标题和正文")
    lines.append("4. 上传配图（按配图建议准备）")
    lines.append("5. 选择分类: 职场/教育")
    lines.append("6. 添加标签")
    lines.append("7. 发布")
    lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    today = datetime.now().strftime("%Y%m%d")
    hotspots_file = os.path.join(os.path.dirname(__file__), "..", "output", f"hotspots_{today}.json")

    if len(sys.argv) > 1:
        hotspots_file = sys.argv[1]

    if not os.path.exists(hotspots_file):
        print(f"热点文件不存在: {hotspots_file}")
        print("请先运行: python scripts/fetch_hotspots.py")
        exit(1)

    print("=" * 60)
    print(" AI 内容生成系统启动")
    print("=" * 60)

    batch = generate_full_batch(hotspots_file)
    output_dir = os.path.join(os.path.dirname(__file__), "..", "output", batch["date"])
    save_full_batch(batch, output_dir)

    print("\n" + "=" * 60)
    print(" 内容生成完成！")
    print(f" 输出目录: {output_dir}")
    print("=" * 60)
