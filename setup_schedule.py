#!/usr/bin/env python3
"""
Windows 定时任务一键配置 - 每天早 8:00 自动运行内容生成
用法: python setup_schedule.py
"""

import os
import sys
import subprocess
from pathlib import Path


def main():
    print("=" * 60)
    print(" Windows 定时任务配置")
    print("=" * 60)

    task_name = "XHS_BJH_DailyContent"

    # 定位 pythonw.exe (无控制台窗口)
    python_exe = Path(sys.executable)
    pythonw_exe = python_exe.parent / "pythonw.exe"
    if not pythonw_exe.exists():
        pythonw_exe = python_exe  # fallback

    # 脚本路径
    script_path = Path(__file__).parent / "daily_run.py"
    working_dir = str(Path(__file__).parent)

    print(f"\n任务名称: {task_name}")
    print(f"运行时间: 每天 08:00")
    print(f"执行程序: pythonw.exe")
    print(f"脚本路径: {script_path}")
    print(f"工作目录: {working_dir}")

    # 先删除旧任务（如果存在）
    print(f"\n检查已有任务...")
    check = subprocess.run(
        ["schtasks", "/query", "/tn", task_name],
        capture_output=True, text=True,
    )
    if check.returncode == 0:
        print(f"发现已有任务，正在更新...")
        subprocess.run(
            ["schtasks", "/delete", "/tn", task_name, "/f"],
            capture_output=True, text=True,
        )

    # 创建新任务
    cmd = [
        "schtasks", "/create",
        "/tn", task_name,
        "/tr", f'"{pythonw_exe}" "{script_path}"',
        "/sc", "daily",
        "/st", "08:00",
        "/f",  # 强制创建
    ]

    print(f"\n创建任务...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print("\n" + "=" * 60)
        print(" 定时任务配置成功！")
        print("=" * 60)
        print(f"\n每天上午 08:00 自动运行内容生成系统。")
        print(f"你可以打开「任务计划程序」(taskschd.msc) 查看/修改任务。")
        print(f"\n任务名称: {task_name}")
        print(f"\n如需删除此任务，运行:")
        print(f"  schtasks /delete /tn {task_name} /f")
    else:
        print(f"\n创建失败: {result.stderr}")
        print(f"\n请尝试以管理员身份运行此脚本，或手动创建任务:")
        print(f"  1. 打开「任务计划程序」(taskschd.msc)")
        print(f"  2. 创建基本任务 → 每天 08:00")
        print(f"  3. 操作: 启动程序 {pythonw_exe}")
        print(f'  4. 参数: "{script_path}"')
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
