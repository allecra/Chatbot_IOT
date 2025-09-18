#!/usr/bin/env python3
"""
Script chạy Smart Assistant Chatbot
"""

import sys
import subprocess
import os
from pathlib import Path

def check_requirements():
    """Kiểm tra các yêu cầu cần thiết"""
    print("🔍 Kiểm tra yêu cầu hệ thống...")
    
    # Kiểm tra Python version
    if sys.version_info < (3, 8):
        print("❌ Cần Python 3.8 trở lên")
        return False
    
    # Kiểm tra file requirements
    if not Path("requirements.txt").exists():
        print("❌ Không tìm thấy file requirements.txt")
        return False
    
    # Kiểm tra .env file
    if not Path(".env").exists():
        if Path(".env.example").exists():
            print("⚠️  Chưa có file .env. Vui lòng copy từ .env.example và cấu hình API key")
        else:
            print("⚠️  Chưa có file .env. Vui lòng tạo và cấu hình API key")
        return False
    
    print("✅ Các yêu cầu cơ bản đã đáp ứng")
    return True

def install_dependencies():
    """Cài đặt dependencies"""
    print("📦 Cài đặt dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        print("✅ Đã cài đặt dependencies thành công")
        return True
    except subprocess.CalledProcessError:
        print("❌ Lỗi cài đặt dependencies")
        return False

def check_adb():
    """Kiểm tra ADB connection"""
    print("📱 Kiểm tra kết nối ADB...")
    try:
        result = subprocess.run(["adb", "devices"], capture_output=True, text=True)
        if "device" in result.stdout:
            print("✅ Đã kết nối với Android device")
            return True
        else:
            print("⚠️  Không tìm thấy Android device. Vui lòng:")
            print("   - Kết nối điện thoại qua USB")
            print("   - Bật USB Debugging")
            print("   - Chạy 'adb devices' để kiểm tra")
            return False
    except FileNotFoundError:
        print("⚠️  ADB không được tìm thấy. Vui lòng cài đặt Android SDK Platform Tools")
        return False

def start_server():
    """Khởi động server"""
    print("🚀 Khởi động Smart Assistant Chatbot...")
    print("📍 Server sẽ chạy tại: http://localhost:8000")
    print("🛑 Nhấn Ctrl+C để dừng server")
    print("-" * 50)
    
    try:
        subprocess.run([sys.executable, "main.py"])
    except KeyboardInterrupt:
        print("\n👋 Đã dừng server. Tạm biệt!")
    except Exception as e:
        print(f"❌ Lỗi khởi động server: {e}")

def main():
    """Main function"""
    print("🤖 Smart Assistant Chatbot - Setup & Run")
    print("=" * 50)
    
    # Kiểm tra yêu cầu
    if not check_requirements():
        print("\n❌ Vui lòng khắc phục các vấn đề trên trước khi tiếp tục")
        return
    
    # Cài đặt dependencies (tùy chọn)
    install_choice = input("\n📦 Bạn có muốn cài đặt/cập nhật dependencies? (y/N): ")
    if install_choice.lower() in ['y', 'yes']:
        if not install_dependencies():
            return
    
    # Kiểm tra ADB
    check_adb()
    
    # Khởi động server
    start_choice = input("\n🚀 Bạn có muốn khởi động server? (Y/n): ")
    if start_choice.lower() not in ['n', 'no']:
        start_server()

if __name__ == "__main__":
    main()
