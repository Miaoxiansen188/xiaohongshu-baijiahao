#!/usr/bin/env python3
"""
微信消息通知模块 - 通过 Server酱 推送到微信
注册地址: https://sct.ftqq.com
"""

import json
import os
import sys
import time
import requests
from pathlib import Path
from typing import Optional

# 修复 Windows 下 emoji 编码问题
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SERVERCHAN_URL = "https://sctapi.ftqq.com"


def get_sendkey() -> str:
    """读取 Server酱 SendKey"""
    sendkey = os.environ.get("SERVERCHAN_SENDKEY")

    if not sendkey:
        settings_path = Path.home() / ".claude" / "settings.json"
        if settings_path.exists():
            with open(settings_path, "r", encoding="utf-8") as f:
                settings = json.load(f)
            sendkey = settings.get("env", {}).get("SERVERCHAN_SENDKEY")

    if not sendkey:
        raise ValueError(
            "未找到 SERVERCHAN_SENDKEY。\n"
            "请注册 https://sct.ftqq.com 获取 SendKey，然后:\n"
            "1. 设置环境变量: set SERVERCHAN_SENDKEY=你的SendKey\n"
            "2. 或添加到 .claude/settings.json 的 env 节点"
        )
    return sendkey


def send_notification(title: str, content: str) -> bool:
    """发送微信通知，返回是否成功"""
    sendkey = get_sendkey()
    url = f"{SERVERCHAN_URL}/{sendkey}.send"

    try:
        resp = requests.post(url, data={"title": title, "desp": content}, timeout=15)
        result = resp.json()
        if result.get("code") == 0:
            print(f"  [通知] 微信推送成功")
            return True
        else:
            print(f"  [通知失败] {result.get('message', '未知错误')}")
            return False
    except Exception as e:
        print(f"  [通知异常] {e}")
        return False


def format_daily_summary(date: str, num_topics: int, md_path: str) -> tuple:
    """构建每日摘要通知"""
    title = f"今日内容已生成 - {date}"
    content = (
        f"## 每日内容生成完成\n\n"
        f"**日期**: {date}\n"
        f"**生成话题数**: {num_topics}\n\n"
        f"**发布包路径**:\n"
        f"`{md_path}`\n\n"
        f"---\n"
        f"请检查内容后发布到小红书和百家号。"
    )
    return title, content


def send_xiaohongshu_note(
    index: int,
    topic_title: str,
    title_options: list,
    body: str,
    tags: list,
    cover_text: str,
) -> bool:
    """推送一条小红书笔记到微信，格式可直接复制发布"""
    titles = "\n".join(f"  {t}" for t in title_options[:3])
    tag_str = " ".join(tags)

    content = (
        f"## 小红书笔记 #{index}\n\n"
        f"**话题**: {topic_title}\n\n"
        f"**备选标题**:\n{titles}\n\n"
        f"**正文**:\n{body}\n\n"
        f"**标签**:\n{tag_str}\n\n"
        f"**封面文案**: {cover_text}\n\n"
        f"---\n"
        f"> 复制正文和标签，打开小红书App直接粘贴发布"
    )

    return send_notification(f"📕 笔记#{index} {title_options[0][:30]}", content)


def send_baijiahao_article(
    index: int,
    topic_title: str,
    title_options: list,
    body: str,
    tags: list,
) -> bool:
    """推送一篇百家号文章到微信，格式可直接复制发布"""
    titles = "\n".join(f"  {t}" for t in title_options[:3])
    tag_str = ", ".join(tags)

    content = (
        f"## 百家号文章 #{index}\n\n"
        f"**话题**: {topic_title}\n\n"
        f"**备选标题**:\n{titles}\n\n"
        f"**正文**:\n{body}\n\n"
        f"**标签**:\n{tag_str}\n\n"
        f"---\n"
        f"> 复制正文和标签，打开百家号App直接粘贴发布"
    )

    return send_notification(f"📰 文章#{index} {title_options[0][:30]}", content)


def push_all_content(batch_json_path: str) -> dict:
    """读取内容批次，逐条推送到微信"""
    with open(batch_json_path, "r", encoding="utf-8") as f:
        batch = json.load(f)

    contents = batch.get("contents", [])
    if not contents:
        print("  没有可推送的内容")
        return {"xhs_sent": 0, "bjh_sent": 0}

    xhs_sent = 0
    bjh_sent = 0

    for pkg in contents:
        idx = pkg["index"]
        topic = pkg["topic"]

        # 推送小红书笔记
        xhs = pkg.get("xiaohongshu", {})
        if xhs.get("content"):
            ok = send_xiaohongshu_note(
                index=idx,
                topic_title=topic["title"],
                title_options=xhs.get("title_options", []),
                body=xhs.get("content", ""),
                tags=xhs.get("tags", []),
                cover_text=xhs.get("cover_text", ""),
            )
            if ok:
                xhs_sent += 1
            time.sleep(1)  # Server酱频率限制

        # 推送百家号文章
        bjh = pkg.get("baijiahao", {})
        if bjh.get("content"):
            ok = send_baijiahao_article(
                index=idx,
                topic_title=topic["title"],
                title_options=bjh.get("title_options", []),
                body=bjh.get("content", ""),
                tags=bjh.get("tags", []),
            )
            if ok:
                bjh_sent += 1
            time.sleep(1)

    print(f"  推送完成: 小红书 {xhs_sent} 篇, 百家号 {bjh_sent} 篇")
    return {"xhs_sent": xhs_sent, "bjh_sent": bjh_sent}


if __name__ == "__main__":
    # 测试通知
    print("测试 Server酱 微信通知...")
    try:
        ok = send_notification("测试消息", "如果你看到这条消息，说明通知配置成功！")
        if ok:
            print("通知模块配置正确，请检查微信。")
    except ValueError as e:
        print(f"配置错误: {e}")
