import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import time
import re

def get_news_content(url):
    """爬取新聞內容"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.content, "html.parser")

        # MoneyDJ 新聞內容通常在這些標籤中
        content_selectors = [
            'div.article-content',
            'div.content',
            'div#content',
            'div.news-content',
            'div.article-body',
            'div.entry-content'
        ]

        content = ""
        for selector in content_selectors:
            content_div = soup.select_one(selector)
            if content_div:
                # 移除不必要的標籤
                for tag in content_div.find_all(['script', 'style', 'img', 'iframe']):
                    tag.decompose()
                content = content_div.get_text(strip=True)
                break

        # 如果沒有找到特定的內容區塊，嘗試其他方法
        if not content:
            # 尋找包含大量文字的 div
            all_divs = soup.find_all('div')
            for div in all_divs:
                text = div.get_text(strip=True)
                if len(text) > 200 and '台積電' in text:  # 假設新聞內容應該超過200字且包含關鍵字
                    content = text
                    break

        # 清理文本
        if content:
            # 移除多餘的空白和換行
            content = re.sub(r'\s+', ' ', content)
            # 限制內容長度，避免過長
            if len(content) > 1000:
                content = content[:1000] + "..."

        return content if content else "❌ 無法擷取新聞內容"

    except Exception as e:
        return f"❌ 擷取內容時發生錯誤: {str(e)}"

def scrape_tsmc_news_with_content():
    """爬取台積電新聞並獲取內容"""
    keyword = '台積電'
    url = 'https://www.moneydj.com/kmdj/search/list.aspx?_Query_=' + quote(keyword.encode('utf-8')) + '&_QueryType_=NW'

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.content, "html.parser")

        # 找到新聞表格
        getAllNews = soup.find('table', {'class': 'forumgrid'})

        if not getAllNews:
            print("❌ 找不到新聞區塊")
            return []

        rows = getAllNews.find_all('td')

        # 每篇新聞包含2個td:標題 + 時間
        news_list = []
        for i in range(0, len(rows), 2):
            if i + 1 >= len(rows):
                break

            title_td = rows[i]
            time_td = rows[i + 1]

            a_tag = title_td.find('a')
            if not a_tag:
                continue

            title = a_tag.text.strip()
            href = a_tag.get('href', '').strip()

            # 修正連結格式
            if href and not href.startswith("http"):
                # 處理 ../news/ 這種相對路徑
                if href.startswith("../"):
                    href = href.replace("../", "/kmdj/")
                    href = "https://www.moneydj.com" + href
                elif not href.startswith("/"):
                    href = "https://www.moneydj.com/" + href
                else:
                    href = "https://www.moneydj.com" + href

            date = time_td.text.strip()

            # 爬取新聞內容
            content = ""
            if href:
                content = get_news_content(href)
                # 添加延遲避免過於頻繁的請求
                time.sleep(1)

            # 修改資料結構以符合後續處理需求
            news_data = {
                'title': title,
                'url': href,  # 改用 'url' 而非 'link'
                'date': date,
                'text': content  # 新增 'text' 欄位存放內容
            }

            news_list.append(news_data)

        # 顯示爬取結果
        print(f"\n📊 成功爬取 {len(news_list)} 篇「{keyword}」相關新聞:\n")
        print("=" * 80)

        for idx, news in enumerate(news_list[:5], 1):  # 顯示前5篇
            print(f"\n{idx}. {news['title']}")
            print(f"🕒 發布時間: {news['date']}")
            print(f"🔗 連結: {news['url']}")
            print(f"📄 內容預覽: {news['text'][:100]}..." if news['text'] and len(news['text']) > 100 else f"📄 內容: {news['text']}")
            print("-" * 60)

        print("\n✅ 新聞爬取完成！")
        return news_list  # 返回新聞列表供後續處理

    except Exception as e:
        print(f"❌ 爬取新聞時發生錯誤: {str(e)}")
        return []

# 執行爬蟲
if __name__ == "__main__":
    # 爬取新聞資料
    news_list = scrape_tsmc_news_with_content()

    # 如果有爬取到新聞，可以繼續執行向量化處理
    if news_list:
        print(f"\n🔄 準備進行向量化處理，共 {len(news_list)} 篇新聞...")

        # 檢查是否有有效的文本內容
        valid_news = [news for news in news_list if news.get('text') and len(news['text'].strip()) > 50]
        print(f"📊 其中 {len(valid_news)} 篇新聞包含有效內容")

        if valid_news:
            print("✅ 資料準備完成，可以執行向量化處理程式")
        else:
            print("⚠️  沒有找到足夠的文本內容進行向量化")
    else:
        print("❌ 沒有爬取到任何新聞資料")