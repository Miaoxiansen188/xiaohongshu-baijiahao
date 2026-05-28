#!/usr/bin/env python3
"""
每日工作流 - 一键运行：抓取热点 + AI生成内容
用法: python daily_run.py
"""

import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path

def run_step(name, script_path, *args):
    """运行一个步骤并检查结果"""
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

    base_dir = Path(__file__).parent
    scripts_dir = base_dir / "scripts"
    output_dir = base_dir / "output"
    today = datetime.now().strftime("%Y%m%d")
    date_str = datetime.now().strftime("%Y-%m-%d")

    # Step 1: 抓取热点
    hotspots_file = output_dir / f"hotspots_{today}.json"
    if not run_step("抓取热点", str(scripts_dir / "fetch_hotspots.py")):
        print("\n热点抓取失败，终止任务")
        return 1

    if not hotspots_file.exists():
        print(f"\n热点文件未生成: {hotspots_file}")
        return 1

    # Step 2: AI生成内容
    if not run_step("AI生成内容", str(scripts_dir / "generate_with_ai.py")):
        print("\n内容生成失败，终止任务")
        return 1

    # Step 3: 输出结果
    daily_output = output_dir / date_str
    md_file = daily_output / f"发布包_{date_str}.md"
    json_file = daily_output / f"content_batch_{date_str}.json"

    print("\n" + "="*60)
    print(" 每日内容生成完成！")
    print("="*60)
    print(f"\n输出文件:")
    print(f"  - Markdown发布包: {md_file}")
    print(f"  - JSON数据文件: {json_file}")
    print(f"\n使用方法:")
    print(f"  1. 打开发布包文件查看今日内容")
    print(f"  2. 按发布指南复制到小红书/百家号发布")
    print(f"  3. 建议每天上午 9-10 点发布小红书，下午 2-3 点发布百家号")
    print("="*60 + "\n")

    return 0

if __name__ == "__main__":
    sys.exit(main())
