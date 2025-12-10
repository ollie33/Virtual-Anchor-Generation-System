import subprocess
import os  # 🔧 新增：用於讀取環境變數

# ===== 設定 =====
UNITY_PATH = "/Applications/Unity/Hub/Editor/6000.0.39f1/Unity.app/Contents/MacOS/Unity"
PROJECT_PATH = "/Users/olivia/畢業專題code/Virtual-Anchor-Generation-System/ttt"

# 🔧 新增：獲取環境變數（用於偵錯）
video_filename = os.environ.get("VIDEO_FILENAME", "未設定")
print(f"📹 準備錄影：{video_filename}")

# ===== 啟動 Unity =====
# 🔧 修改：明確傳遞環境變數給 Unity
process = subprocess.Popen([
    UNITY_PATH,
    "-projectPath", PROJECT_PATH,
    "-executeMethod", "PlayModeController.EnterPlayMode",
    "-logFile", "-"  # Unity log 輸出到 stdout
], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=os.environ.copy())

# 即時輸出 log
for line in process.stdout:
    print("Unity:", line.strip())

process.wait()
print("✅ Unity Play Mode 結束，Editor 已關閉")
