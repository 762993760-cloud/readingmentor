from pyngrok import ngrok
import subprocess
import threading
import time
import sys
import os

def start_streamlit():
    """启动 Streamlit 服务器"""
    print("正在启动 Streamlit 服务器...")
    # 直接执行，不使用守护线程
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8559"])

def main():
    """主函数"""
    # 可选：设置 ngrok auth token
    # ngrok.set_auth_token("YOUR_AUTH_TOKEN")
    
    # 启动 Streamlit 服务器（后台运行）
    streamlit_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8559"]
    )
    
    # 等待 Streamlit 启动
    print("等待 Streamlit 启动...")
    time.sleep(15)
    
    # 启动 ngrok 隧道
    print("正在启动 ngrok 隧道...")
    try:
        # 连接到本地 Streamlit 服务器
        public_url = ngrok.connect(8559)
        print(f"\n✅ 应用已上线！")
        print(f"🔗 公共访问 URL: {public_url}")
        print(f"💡 提示：复制上面的 URL 分享给其他人")
        print(f"⏰ 注意：免费版 ngrok 连接会在 8 小时后过期")
        print(f"\n按 Ctrl+C 停止服务...")
        
        # 保持程序运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在关闭服务...")
        # 关闭 ngrok 隧道
        ngrok.kill()
        # 关闭 Streamlit 进程
        streamlit_process.terminate()
        try:
            streamlit_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            streamlit_process.kill()
        print("服务已停止")
    except Exception as e:
        print(f"错误: {e}")
        ngrok.kill()
        streamlit_process.terminate()

if __name__ == "__main__":
    main()