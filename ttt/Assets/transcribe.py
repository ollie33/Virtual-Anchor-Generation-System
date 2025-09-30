import whisper
import sys
import warnings

# 忽略警告訊息
warnings.filterwarnings("ignore", category=UserWarning, message="FP16 is not supported on CPU")

# 設定 stdout 的編碼為 UTF-8
sys.stdout.reconfigure(encoding='utf-8')

def transcribe_audio(audio_path):
    # 加載模型
    model = whisper.load_model("base")  # 選擇模型 (tiny, base, small, medium, large)
    
    # 指定語言為中文 (zh)
    result = model.transcribe(audio_path, language="zh")  # 指定語言為中文

    return result["text"]

if __name__ == "__main__":
    # 檢查命令行參數是否包含音檔路徑
    if len(sys.argv) < 2:
        print("❌ 請提供音檔路徑！")
        sys.exit(1)

    audio_file = sys.argv[1]
    print("🎤 辨識中，請稍候...")
    
    # 執行語音辨識
    transcript = transcribe_audio(audio_file)
    
    # 輸出結果
    print("✅ 語音辨識結果：")
    print(transcript)
