import socket
import time
import sys

def send_command(cmd, max_retries=30, retry_delay=1):
    """發送指令到 Unity，帶重試機制"""
    for attempt in range(max_retries):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(5)  # 設置連接超時為 5 秒
                s.connect(("127.0.0.1", 5005))
                s.sendall(cmd.encode("utf-8"))
                
                print(f"✅ 已連接到 Unity Command Server")
                
                while True:
                    data = s.recv(1024)
                    if not data:
                        break
                    
                    msg = data.decode("utf-8").strip()
                    print("Unity 回應:", msg)
                    
                    if msg == "done":
                        print("✅ Play Mode 結束，錄影完成")
                        return True
                    elif msg == "playing":
                        print("🎬 Unity 開始錄影中...")
                
                return True
                
        except (ConnectionRefusedError, OSError) as e:
            if attempt < max_retries - 1:
                print(f"⏳ 等待 Unity Command Server 啟動... ({attempt + 1}/{max_retries})")
                time.sleep(retry_delay)
            else:
                print(f"❌ 無法連接到 Unity Command Server (端口 5005)")
                print("   請確認 Unity Editor 正在運行並且已載入專案")
                print(f"   錯誤詳情: {e}")
                sys.exit(1)
        except socket.timeout:
            if attempt < max_retries - 1:
                print(f"⏳ 連接超時，正在重試... ({attempt + 1}/{max_retries})")
                time.sleep(retry_delay)
            else:
                print(f"❌ 連接 Unity Command Server 超時")
                print("   請確認 Unity Editor 正在運行並且已載入專案")
                sys.exit(1)
        except Exception as e:
            print(f"❌ 發生未預期的錯誤: {e}")
            sys.exit(1)
    
    return False

print(">>> 指令：play")
send_command("play")

print(">>> 等待 Unity 錄影結束...")
