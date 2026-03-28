import os
from google.cloud import texttospeech

# 設定 Google TTS API 金鑰（從環境變數讀取）
import os
from pathlib import Path

# 如果環境變數未設定，使用預設路徑
if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
    base_dir = Path(__file__).parent
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(base_dir / "bright-vision-451909-v0-7172b08f6d9e.json")

client = texttospeech.TextToSpeechClient()
print("Google TTS API 連線成功！")

def text_to_speech(text, output_folder="/Users/olivia/畢業專題code/Virtual-Anchor-Generation-System/ttt/Assets/audio", output_filename="audio.wav"):
    clean_text = text.replace("*", "")

    synthesis_input = texttospeech.SynthesisInput(text=clean_text)

    voice = texttospeech.VoiceSelectionParams(
        language_code="cmn-TW",
        name="cmn-TW-Wavenet-A",
        ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
    )

    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.LINEAR16,
        speaking_rate=1.2
    )

    response = client.synthesize_speech(
        input=synthesis_input, voice=voice, audio_config=audio_config
    )

    os.makedirs(output_folder, exist_ok=True)
    output_path = os.path.join(output_folder, output_filename)

    with open(output_path, "wb") as out:
        out.write(response.audio_content)
        print(f"AI 語音已儲存至 {output_path}")

if __name__ == "__main__":
    script_path = "/Users/olivia/畢業專題code/Virtual-Anchor-Generation-System/ttt/Assets/script/script.txt"
    with open(script_path, "r", encoding="utf-8") as file:
        script_text = file.read()

    text_to_speech(script_text)
