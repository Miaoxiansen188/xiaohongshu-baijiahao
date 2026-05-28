#!/usr/bin/env python3
"""
每日工作流 - 一键运行：抓取热点 + AI生成内容 + 封面图 + 微信通知
用法: python daily_run.py
"""

import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent
SCRIPTS_DIR = BASE_DIR / "scripts"
OUTPUT_DIR = BASE_DIR / "output"


def run_step(name, script_path, *args):
    """运行一个子脚本"""
    print(f"\n{'='*60}")
    print(f" 步骤: {name}")
    print(f"{'='*60}")

    cmd = [sys.executable, script_path] + list(args)
    result = subprocess.run(cmd, capture_output=False, text=True)

    if result.returncode != 0:
        print(f"[错误] {name} 执行失败")
        return False
    return True


def main():
    print("\n" + "="*60)
    print(" 小红书 + 百家号 每日内容生成系统")
    print(f" 日期: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    today = datetime.now().strftime("%Y%m%d")
    date_str = datetime.now().strftime("%Y-%m-%d")

    # Step 1: 抓取热点
    hotspots_file = OUTPUT_DIR / f"hotspots_{today}.json"
    if not run_step("抓取热点", str(SCRIPTS_DIR / "fetch_hotspots.py")):
        print("\n热点抓取失败，终止任务")
        return 1

    if not hotspots_file.exists():
        print(f"\n热点文件未生成: {hotspots_file}")
        return 1

    # Step 2: AI生成内容
    if not run_step("AI生成内容", str(SCRIPTS_DIR / "generate_with_ai.py")):
        print("\n内容生成失败，终止任务")
        return 1

    daily_output = OUTPUT_DIR / date_str
    json_file = daily_output / f"content_batch_{date_str}.json"
    md_file = daily_output / f"发布包_{date_str}.md"

    if not json_file.exists():
        print(f"\n内容批次文件未生成: {json_file}")
        return 1

    # Step 3: 生成封面图
    run_step("生成封面图", str(SCRIPTS_DIR / "generate_images.py"), str(json_file))

    # Step 4: 输出结果汇总
    print("\n" + "="*60)
    print(" 每日内容生成完成！")
    print("="*60)
    print(f"\n输出文件:")
    print(f"  - Markdown发布包: {md_file}")
    print(f"  - JSON数据文件: {json_file}")

    img_dir = daily_output / "images"
    if img_dir.exists():
        imgs = list(img_dir.glob("*.png"))
        print(f"  - 封面图片: {len(imgs)} 张 (位于 {img_dir})")
    else:
        print(f"  - 封面图片: (未生成，请检查 SILICONFLOW_API_KEY 配置)")

    print(f"\n使用方法:")
    print(f"  1. 打开发布包文件查看今日内容")
    print(f"  2. 按发布指南复制到小红书/百家号发布")
    print(f"  3. 建议每天上午 9-10 点发布小红书，下午 2-3 点发布百家号")
    print("="*60)

    # Step 5: 微信直达 — 逐条推送内容到微信（手机端直接复制发布）
    print(f"\n{'='*60}")
    print(" 步骤: 微信直达推送")
    print(f"{'='*60}")
    sys.path.insert(0, str(SCRIPTS_DIR))
    try:
        from notify import push_all_content, send_notification
        # 逐条推送完整内容
        push_all_content(str(json_file))
        # 再发一条汇总
        send_notification(
            f"今日内容推送完毕 - {date_str}",
            f"共 {4} 组内容已发到微信\n\n可直接在手机上复制粘贴发布到小红书/百家号。"
        )
        print("  全部内容已推送至微信！打开微信即可查看/发布。")
    except ValueError as e:
        print(f"  微信推送跳过（未配置）: {e}")
    except Exception as e:
        print(f"  微信推送异常: {e}")

    print("="*60 + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
