import cloudinary
import cloudinary.uploader
from cloudinary.utils import cloudinary_url
import os
import requests
from datetime import date #用於獲取當前日期
#from main import stock_symbol as Stock #導入main的變數，並命名為Stock
import sys

sys.stdout.reconfigure(encoding='utf-8') #強制UTF-8解碼
     
cloudinary.config( 
    cloud_name = "dwfqcq0zs", 
    api_key = "989483161667462", 
    api_secret = "1ih6OOnM6huvcb9b2crZpNuEL6o",
    secure=True
)

Date = date.today().strftime('%Y%m%d')
Path = "ttt/Assets/Recordings/"
stock_symbol = sys.argv[1].strip()  # 接收 Flask 傳來的參數
print(f"接收到股票代號: {stock_symbol}")
#Stock = "2330"

# 上傳影片
print(f"🔺正在上傳影片...")
cloudinary.uploader.upload(f"{Path}/{Date}_{stock_symbol}_1.webm", 
  asset_folder = "test", 
  public_id = f"{Date}_{stock_symbol}_1",
  overwrite = True, 
  notification_url = "https://mysite.example.com/notify_endpoint", 
  resource_type = "video")
cloudinary.uploader.upload(f"{Path}/{Date}_{stock_symbol}_2.webm", 
  asset_folder = "test", 
  public_id = f"{Date}_{stock_symbol}_2",
  overwrite = True, 
  notification_url = "https://mysite.example.com/notify_endpoint", 
  resource_type = "video")
cloudinary.uploader.upload(f"{Path}/{Date}_{stock_symbol}_3.webm", 
  asset_folder = "test", 
  public_id = f"{Date}_{stock_symbol}_3",
  overwrite = True, 
  notification_url = "https://mysite.example.com/notify_endpoint", 
  resource_type = "video")
cloudinary.uploader.upload(f"{Path}/{Date}_{stock_symbol}_4.webm", 
  asset_folder = "test", 
  public_id = f"{Date}_{stock_symbol}_4",
  overwrite = True, 
  notification_url = "https://mysite.example.com/notify_endpoint", 
  resource_type = "video")

# 串接影片
print(f"\n正在串接影片...")
VideoID = [f'{Date}_{stock_symbol}_1', f'{Date}_{stock_symbol}_2', f'{Date}_{stock_symbol}_3', f'{Date}_{stock_symbol}_4']
BaseVideo = VideoID[0] #基礎影片
VideoForm = {
    'width': 1280,
    'height': 720,
    'crop': 'fill' #fill裁切多餘部分
}
# 自定義transformations變數，儲存cloudinary API的步驟
transformations = [VideoForm]
# 串接
for i in range(1, len(VideoID)):
    next_clip_id = VideoID[i]
    
    splice_transformation = {
        'overlay': f'video:{next_clip_id}', #overlay疊加(因有splice，所以不是直接疊上去，而是串接在後面)
        
        **VideoForm, #**=將VideoForm內容複製過來
        
        'flags': ['splice', 'layer_apply'] #splice串接  layer_apply結尾
    }
    
    transformations.append(splice_transformation)
# 生成影片的URL
final_video_url, _ = cloudinary_url(
    BaseVideo,
    resource_type="video",
    transformation=transformations, #transformation=cloudinary_url的參數
    format="webm",
    #quality="90",
    #streaming_profile="high"
    flags="attachment"
)
print(f"生成的拼接 URL: {final_video_url}")

# 下載影片
# 🔧 修改：output_filename 預設值加上路徑，儲存到 ttt/Assets/Recordings/
def download_video(url, output_filename=f"{Path}{Date}_{stock_symbol}.webm"):
    print(f"\n📥 正在從 Cloudinary 下載影片...")
    print(f" 目標 URL: {url[:100]}...") # 顯示部分 URL
    
    try:
        response = requests.get(url, stream=True) #stream=True確保可以處理大檔案
        response.raise_for_status() #檢查HTTP狀態碼(不是200輸出錯誤)
        
        # 打開本地檔案進行寫入(w=寫入 b=二進位)
        with open(output_filename, 'wb') as f: #f確保檔案會被自動關閉，防止檔案損壞或資源洩漏
            # 分塊寫入檔案
            for chunk in response.iter_content(chunk_size=8192): #分割成8KB載入記憶體
                if chunk: # 過濾掉空數據包
                    f.write(chunk)
                    
        cloudinary.uploader.upload(f"{Path}/{Date}_{stock_symbol}.webm", 
        asset_folder = "test", 
        public_id = f"{Date}_{stock_symbol}",
        overwrite = True, 
        notification_url = "https://mysite.example.com/notify_endpoint", 
        resource_type = "video")

        print(f"✨ 成功！拼接影片已儲存於：{os.path.abspath(output_filename)}")
  
    except requests.exceptions.RequestException as e:
        print(f"❌ 下載失敗！請檢查您的網路連線和 Cloudinary 帳戶狀態。錯誤訊息: {e}")
    except Exception as e:
        print(f"❌ 儲存檔案時發生錯誤: {e}")

# 🔧 修改：DownloadPath 加上路徑前綴，儲存到 ttt/Assets/Recordings/
DownloadPath = f"{Path}{Date}_{stock_symbol}.webm" #完整路徑+檔名
download_video(final_video_url, DownloadPath)
