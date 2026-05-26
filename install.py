#!/usr/bin/env python3
"""
安装脚本 - 一键部署火灾检测系统的所有依赖库
"""

import sys
import subprocess
import platform
import os

# 依赖库列表
REQUIREMENTS = [
    # 核心依赖
    "PyQt5>=5.15.0",
    "opencv-python>=4.8.0",
    "numpy>=1.21.0",
    
    # 数据处理与可视化
    "pandas>=1.3.0",
    "matplotlib>=3.5.0",
    "seaborn>=0.11.0",
    "scikit-learn>=1.0.0",
    
    # 网络请求（用于下载模型）
    "requests>=2.25.0",
    
    # YOLOv8 (可选，仅在需要训练模型时安装)
    # "ultralytics>=8.0.0",
]

# 可选依赖（仅在需要训练模型时安装）
OPTIONAL_REQUIREMENTS = [
    "ultralytics>=8.0.0",
]

def check_python_version():
    """检查 Python 版本"""
    print("检查 Python 版本...")
    version = sys.version_info
    print(f"当前 Python 版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or version.minor < 8:
        print("错误: Python 版本需要 3.8 或更高")
        return False
    return True

def install_package(package):
    """安装单个包"""
    try:
        print(f"安装 {package}...")
        # 检查是否在虚拟环境中
        in_venv = hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
        
        # 如果在虚拟环境中，不使用 --user 选项
        if in_venv:
            print("在虚拟环境中，直接安装依赖")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )
        else:
            # 不在虚拟环境中，使用 --user 选项
            print("不在虚拟环境中，使用 --user 选项安装依赖")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "--user", package],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )
        if result.returncode == 0:
            print(f"[OK] {package} 安装成功")
            return True
        else:
            print(f"[ERROR] {package} 安装失败")
            # 尝试打印错误信息，如果失败则捕获异常
            try:
                print(f"错误信息: {result.stderr}")
            except UnicodeDecodeError:
                print("错误信息: 无法解码错误输出")
            return False
    except Exception as e:
        print(f"[ERROR] 安装 {package} 时出错: {e}")
        return False

def install_requirements():
    """安装所有依赖"""
    print("开始安装依赖...")
    print("=" * 60)
    
    # 安装核心依赖
    core_success = True
    for package in REQUIREMENTS:
        if not install_package(package):
            core_success = False
    
    print("=" * 60)
    
    # 询问是否安装可选依赖
    if core_success:
        install_optional = input("是否安装可选依赖（用于模型训练）? (y/n): ").strip().lower()
        if install_optional == 'y':
            print("安装可选依赖...")
            print("=" * 60)
            for package in OPTIONAL_REQUIREMENTS:
                install_package(package)
            print("=" * 60)
    
    return core_success

def check_installation():
    """检查关键依赖是否安装成功"""
    print("检查安装结果...")
    
    key_packages = ["PyQt5", "cv2", "numpy", "pandas"]
    installed = []
    missing = []
    
    for package in key_packages:
        try:
            if package == "cv2":
                import cv2
            else:
                __import__(package)
            installed.append(package)
        except ImportError:
            missing.append(package)
    
    if installed:
        print(f"[OK] 已安装: {', '.join(installed)}")
    if missing:
        print(f"[ERROR] 缺少: {', '.join(missing)}")
    
    return len(missing) == 0

def main():
    """主函数"""
    print("火灾检测系统依赖安装脚本")
    print("=" * 60)
    
    # 检查 Python 版本
    if not check_python_version():
        sys.exit(1)
    
    # 安装依赖
    success = install_requirements()
    
    # 检查安装结果
    check_installation()
    
    print("=" * 60)
    if success:
        print("[OK] 安装完成！")
        print("\n接下来可以运行:")
        print("  python main.py - 启动应用程序")
        print("  python train_yolo.py - 训练模型（需要安装可选依赖）")
    else:
        print("[ERROR] 安装过程中出现错误，请查看上面的错误信息")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
