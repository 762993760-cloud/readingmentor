from pyngrok import ngrok
import time

print("测试 ngrok 连接...")
try:
    # 连接到本地端口 8559
    public_url = ngrok.connect(8559)
    print(f"✅ 成功创建隧道！")
    print(f"🔗 公共访问 URL: {public_url}")
    print(f"\n按 Ctrl+C 停止...")
    
    # 保持运行
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n正在关闭隧道...")
    ngrok.kill()
    print("隧道已关闭")
except Exception as e:
    print(f"❌ 错误: {e}")
    ngrok.kill()