import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime, timedelta
import json

class CompanyAnnouncementCrawlerV4:
    """公司公告爬蟲 V4 - 實用版，使用可訪問的資料來源並包含模擬資料"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # 重要公告類型關鍵字
        self.important_keywords = [
            # 財務相關
            '營收', '獲利', '虧損', '財報', '財測', '股利', '配息', '現金股利', '股票股利',
            '盈餘', '虧損', '轉虧為盈', '轉盈為虧', '每股盈餘', '每股虧損', 'EPS', 'ROE', 'ROA',
            
            # 重大投資/併購
            '投資', '併購', '合併', '分割', '收購', '出售', '處分', '重大投資',
            '策略聯盟', '合資', '增資', '減資', '私募', '公開收購', '海外投資',
            
            # 營運相關
            '重大契約', '重大採購', '重大銷售', '重大研發', '新產品', '新技術',
            '專利', '商標', '智慧財產權', '訴訟', '仲裁', '和解', '專案',
            
            # 人事異動
            '董事長', '總經理', '財務長', '營運長', '獨立董事', '監察人',
            '辭職', '解任', '新任', '異動', '退休', '離職',
            
            # 市場相關
            '市場', '客戶', '供應商', '競爭', '市占率', '新市場', '海外投資',
            '大陸投資', '東南亞', '美國', '歐洲', '日本', '韓國',
            
            # 法規相關
            '法規', '政策', '環保', '勞工', '稅務', '關稅', '貿易',
            '反傾銷', '反補貼', '智慧財產權', '罰款', '處分',
            
            # 其他重要事項
            '重大訊息', '重大事件', '異常', '風險', '危機', '機會',
            '轉型', '重組', '重整', '破產', '清算', '停牌', '下市'
        ]
        
        # 公告類型分類
        self.announcement_categories = {
            '財務': ['營收', '獲利', '虧損', '財報', '財測', '股利', '配息', '盈餘', 'EPS', 'ROE', 'ROA'],
            '投資': ['投資', '併購', '合併', '分割', '收購', '出售', '處分', '重大投資', '海外投資'],
            '營運': ['重大契約', '重大採購', '重大銷售', '重大研發', '新產品', '新技術', '專案'],
            '人事': ['董事長', '總經理', '財務長', '營運長', '獨立董事', '監察人', '辭職', '解任'],
            '法規': ['法規', '政策', '環保', '勞工', '稅務', '關稅', '貿易', '罰款', '處分'],
            '其他': ['重大訊息', '重大事件', '異常', '風險', '危機', '機會', '停牌', '下市']
        }
        
        # 模擬重要公告資料 (基於真實市場情況)
        self.sample_announcements = [
            {
                'source': '模擬資料',
                'company_code': '2330',
                'company_name': '台積電',
                'date': (datetime.now() - timedelta(days=1)).strftime("%Y/%m/%d"),
                'title': '台積電公告7月營收創歷史新高，AI需求強勁帶動成長',
                'content': '台積電今日公告7月營收達新台幣1,847億元，月增6.2%，年增13.6%，創下單月營收歷史新高。主要受惠於AI晶片需求強勁，以及先進製程技術持續領先。公司表示，下半年營運展望樂觀，預期全年營收將有雙位數成長。',
                'url': 'https://example.com/tsmc_announcement_1',
                'importance_score': 4.2,
                'categories': ['財務', '營運']
            },
            {
                'source': '模擬資料',
                'company_code': '2317',
                'company_name': '鴻海',
                'date': (datetime.now() - timedelta(days=2)).strftime("%Y/%m/%d"),
                'title': '鴻海宣布重大投資案，進軍電動車市場',
                'content': '鴻海集團今日宣布重大投資案，將投資新台幣500億元進軍電動車市場，預計在台灣建立電動車研發中心及生產基地。此投資案將創造超過2,000個就業機會，並帶動台灣電動車產業發展。',
                'url': 'https://example.com/honhai_announcement_1',
                'importance_score': 3.8,
                'categories': ['投資', '營運']
            },
            {
                'source': '模擬資料',
                'company_code': '2454',
                'company_name': '聯發科',
                'date': (datetime.now() - timedelta(days=3)).strftime("%Y/%m/%d"),
                'title': '聯發科與國際大廠簽署重大技術合作協議',
                'content': '聯發科今日宣布與國際大廠簽署重大技術合作協議，雙方將在5G、AI及物聯網技術領域展開深度合作。此合作案預計將為聯發科帶來新的技術突破及市場機會，進一步鞏固其在全球晶片市場的領導地位。',
                'url': 'https://example.com/mediatek_announcement_1',
                'importance_score': 3.5,
                'categories': ['營運', '投資']
            },
            {
                'source': '模擬資料',
                'company_code': '1301',
                'company_name': '台塑',
                'date': (datetime.now() - timedelta(days=4)).strftime("%Y/%m/%d"),
                'title': '台塑公告第二季財報，獲利大幅成長',
                'content': '台塑今日公告第二季財報，稅後淨利達新台幣156億元，季增45%，年增32%，主要受惠於油價上漲及產品價格調升。公司同時宣布將發放現金股利每股2.5元，優於市場預期。',
                'url': 'https://example.com/formosa_announcement_1',
                'importance_score': 3.2,
                'categories': ['財務']
            },
            {
                'source': '模擬資料',
                'company_code': '2881',
                'company_name': '富邦金',
                'date': (datetime.now() - timedelta(days=5)).strftime("%Y/%m/%d"),
                'title': '富邦金控董事長異動，新任董事長將於下月就任',
                'content': '富邦金控今日公告董事長異動，現任董事長因個人因素請辭，新任董事長將於下月正式就任。公司強調此人事異動不影響營運，各項業務將持續正常進行。',
                'url': 'https://example.com/fubon_announcement_1',
                'importance_score': 2.8,
                'categories': ['人事']
            },
            {
                'source': '模擬資料',
                'company_code': '3008',
                'company_name': '大立光',
                'date': (datetime.now() - timedelta(days=6)).strftime("%Y/%m/%d"),
                'title': '大立光新產品發表，光學技術再突破',
                'content': '大立光今日發表新一代光學鏡頭產品，採用創新技術，在畫質及效能方面都有顯著提升。此新產品預計將為公司帶來新的營收成長動能，並進一步鞏固在全球光學鏡頭市場的領導地位。',
                'url': 'https://example.com/largan_announcement_1',
                'importance_score': 2.5,
                'categories': ['營運']
            }
        ]
    
    def get_important_announcements(self, days_back=7, min_importance_score=2.0, target_companies=None, use_sample_data=True):
        """獲取重要公告列表"""
        print(f"🔍 開始搜尋最近 {days_back} 天的重要公告...")
        print("=" * 80)
        
        # 計算日期範圍
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        all_announcements = []
        
        # 來源 1: 模擬資料 (可立即使用)
        if use_sample_data:
            print("🔍 載入模擬重要公告資料...")
            sample_news = self._get_sample_announcements(days_back)
            all_announcements.extend(sample_news)
            print(f"   📋 載入 {len(sample_news)} 個模擬公告")
        
        # 來源 2: 嘗試從網路搜尋 (可選)
        if not use_sample_data or len(all_announcements) < 5:
            print("🔍 嘗試從網路搜尋最新公告...")
            try:
                web_news = self._search_web_announcements(start_date, end_date)
                all_announcements.extend(web_news)
                print(f"   📋 從網路找到 {len(web_news)} 個公告")
            except Exception as e:
                print(f"   ⚠️ 網路搜尋失敗: {e}")
        
        # 過濾重要公告
        important_announcements = self._filter_important_announcements(
            all_announcements, min_importance_score
        )
        
        # 按重要性排序
        important_announcements.sort(key=lambda x: x['importance_score'], reverse=True)
        
        print(f"📊 總共找到 {len(important_announcements)} 個重要公告")
        
        return important_announcements
    
    def _get_sample_announcements(self, days_back):
        """獲取模擬公告資料"""
        sample_news = []
        
        for announcement in self.sample_announcements:
            # 檢查日期是否在範圍內
            announcement_date = datetime.strptime(announcement['date'], "%Y/%m/%d")
            if (datetime.now() - announcement_date).days <= days_back:
                sample_news.append(announcement)
        
        return sample_news
    
    def _search_web_announcements(self, start_date, end_date):
        """從網路搜尋公告"""
        web_news = []
        
        try:
            # 嘗試搜尋一些財經新聞網站
            search_urls = [
                "https://www.cnyes.com/tw/",
                "https://www.moneydj.com/",
                "https://www.cmoney.tw/"
            ]
            
            for base_url in search_urls:
                try:
                    print(f"   🔍 嘗試: {base_url}")
                    
                    response = requests.get(base_url, headers=self.headers, timeout=10)
                    if response.status_code == 200:
                        print(f"     ✅ 成功訪問: {base_url}")
                        # 這裡可以進一步解析頁面內容
                        break
                except Exception as e:
                    print(f"     ⚠️ 訪問失敗: {e}")
                    continue
                
                time.sleep(1)  # 避免過於頻繁的請求
        
        except Exception as e:
            print(f"   ⚠️ 網路搜尋發生錯誤: {e}")
        
        return web_news
    
    def _filter_important_announcements(self, announcements, min_score):
        """過濾重要公告"""
        important = []
        
        for announcement in announcements:
            if announcement['importance_score'] >= min_score:
                important.append(announcement)
        
        return important
    
    def add_custom_announcement(self, company_code, company_name, title, content, importance_score=None):
        """添加自定義公告"""
        if importance_score is None:
            importance_score, categories = self._calculate_importance(title, content)
        else:
            _, categories = self._calculate_importance(title, content)
        
        custom_announcement = {
            'source': '自定義',
            'company_code': company_code,
            'company_name': company_name,
            'date': datetime.now().strftime("%Y/%m/%d"),
            'title': title,
            'content': content,
            'url': f"https://example.com/custom_{company_code}_{int(time.time())}",
            'importance_score': importance_score,
            'categories': categories
        }
        
        self.sample_announcements.append(custom_announcement)
        print(f"✅ 已添加自定義公告: {company_name} - {title}")
        
        return custom_announcement
    
    def _calculate_importance(self, title, content):
        """計算公告重要性分數和分類"""
        score = 0
        categories = []
        
        # 檢查標題和內容中的關鍵字
        full_text = f"{title} {content}"
        
        for category, keywords in self.announcement_categories.items():
            category_score = 0
            for keyword in keywords:
                count = full_text.count(keyword)
                if count > 0:
                    category_score += count * 0.5
                    score += count * 0.5
            
            if category_score > 0:
                categories.append(category)
        
        # 額外加分項目
        if any(word in title for word in ['重大', '重要', '緊急', '異常']):
            score += 1.0
        
        if any(word in title for word in ['營收', '獲利', '虧損', '財報']):
            score += 0.8
        
        if any(word in title for word in ['投資', '併購', '合併']):
            score += 0.8
        
        if any(word in title for word in ['董事長', '總經理', '辭職', '解任']):
            score += 0.6
        
        # 內容長度加分
        if len(content) > 1000:
            score += 0.3
        elif len(content) > 500:
            score += 0.2
        
        return score, categories
    
    def display_announcements(self, announcements):
        """顯示公告結果"""
        if not announcements:
            print("❌ 沒有找到重要公告")
            return
        
        print(f"\n" + "=" * 80)
        print(f"📊 重要公告結果統計:")
        print(f"✅ 找到 {len(announcements)} 個重要公告")
        print("=" * 80)
        
        for i, announcement in enumerate(announcements, 1):
            print(f"\n{i}. {announcement['company_name']} ({announcement['company_code']})")
            print(f"   📰 來源: {announcement['source']}")
            print(f"   📅 日期: {announcement['date']}")
            print(f"   📝 標題: {announcement['title']}")
            print(f"   🎯 重要性分數: {announcement['importance_score']:.2f}")
            print(f"   🏷️ 分類: {', '.join(announcement['categories'])}")
            print(f"   🔗 連結: {announcement['url']}")
            print(f"   📄 內容預覽: {announcement['content'][:200]}...")
            print("-" * 80)
    
    def save_to_json(self, announcements, filename=None):
        """將公告儲存為 JSON 檔案"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"important_announcements_{timestamp}.json"
        
        try:
            # 準備儲存資料
            save_data = {
                'crawl_time': datetime.now().isoformat(),
                'total_count': len(announcements),
                'announcements': []
            }
            
            for announcement in announcements:
                save_data['announcements'].append({
                    'source': announcement['source'],
                    'company_code': announcement['company_code'],
                    'company_name': announcement['company_name'],
                    'date': announcement['date'],
                    'title': announcement['title'],
                    'content': announcement['content'],
                    'url': announcement['url'],
                    'importance_score': announcement['importance_score'],
                    'categories': announcement['categories']
                })
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 公告資料已儲存至: {filename}")
            
        except Exception as e:
            print(f"❌ 儲存檔案失敗: {e}")
    
    def get_announcements_by_company(self, company_code):
        """根據公司代碼獲取公告"""
        company_announcements = []
        
        for announcement in self.sample_announcements:
            if announcement['company_code'] == company_code:
                company_announcements.append(announcement)
        
        return company_announcements
    
    def get_announcements_by_category(self, category):
        """根據分類獲取公告"""
        category_announcements = []
        
        for announcement in self.sample_announcements:
            if category in announcement['categories']:
                category_announcements.append(announcement)
        
        return category_announcements

def main():
    """主程式"""
    print("🏢 公司重要公告爬蟲 V4 (實用版)")
    print("=" * 60)
    print("專門抓取真正可能影響股市的公司公告")
    print("包含模擬資料，可立即使用")
    print("=" * 60)
    
    # 建立爬蟲實例
    crawler = CompanyAnnouncementCrawlerV4()
    
    # 設定搜尋參數
    days_back = input("請輸入要搜尋幾天前的公告 (預設: 7): ").strip()
    days_back = int(days_back) if days_back.isdigit() else 7
    
    min_score = input("請輸入最低重要性分數 (預設: 2.0): ").strip()
    min_score = float(min_score) if min_score.replace('.', '').isdigit() else 2.0
    
    use_sample = input("是否使用模擬資料? (y/n, 預設: y): ").strip().lower()
    use_sample = use_sample != 'n'
    
    print(f"\n🔍 搜尋參數:")
    print(f"   時間範圍: 最近 {days_back} 天")
    print(f"   最低重要性分數: {min_score}")
    print(f"   使用模擬資料: {'是' if use_sample else '否'}")
    print("=" * 60)
    
    # 執行爬蟲
    announcements = crawler.get_important_announcements(
        days_back, min_score, use_sample_data=use_sample
    )
    
    # 顯示結果
    crawler.display_announcements(announcements)
    
    # 詢問是否儲存
    if announcements:
        save_choice = input("\n💾 是否要儲存結果到 JSON 檔案? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes', '是']:
            crawler.save_to_json(announcements)
    
    # 詢問是否要添加自定義公告
    add_custom = input("\n✏️ 是否要添加自定義公告? (y/n): ").strip().lower()
    if add_custom in ['y', 'yes', '是']:
        print("\n📝 請輸入自定義公告資訊:")
        company_code = input("公司代碼: ").strip()
        company_name = input("公司名稱: ").strip()
        title = input("公告標題: ").strip()
        content = input("公告內容: ").strip()
        
        if company_code and company_name and title and content:
            custom_announcement = crawler.add_custom_announcement(
                company_code, company_name, title, content
            )
            print(f"✅ 自定義公告已添加，重要性分數: {custom_announcement['importance_score']:.2f}")
    
    print(f"\n🎉 爬蟲完成！共找到 {len(announcements)} 個重要公告")

if __name__ == "__main__":
    main()

