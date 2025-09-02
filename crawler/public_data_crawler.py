import requests
from bs4 import BeautifulSoup
import re
import time
import random
from datetime import datetime, timedelta
import json

class PublicDataCrawler:
    """公開資料爬蟲 - 專門爬取政府公開資料和穩定財經來源"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # 政府公開資料來源（無反爬蟲）
        self.public_sources = {
            '央行統計資料': {
                'base_url': 'https://www.cbc.gov.tw/',
                'data_urls': [
                    'https://www.cbc.gov.tw/public/Attachment/',
                    'https://www.cbc.gov.tw/public/Attachment1/'
                ],
                'type': 'government'
            },
            '財政部統計資料': {
                'base_url': 'https://www.mof.gov.tw/',
                'data_urls': [
                    'https://www.mof.gov.tw/statistics/',
                    'https://www.mof.gov.tw/statistics1/'
                ],
                'type': 'government'
            },
            '主計總處統計資料': {
                'base_url': 'https://www.dgbas.gov.tw/',
                'data_urls': [
                    'https://www.dgbas.gov.tw/statistics/',
                    'https://www.dgbas.gov.tw/statistics1/'
                ],
                'type': 'government'
            },
            '證交所公開資訊': {
                'base_url': 'https://www.twse.com.tw/',
                'data_urls': [
                    'https://www.twse.com.tw/zh/',
                    'https://www.twse.com.tw/zh/listed/listing-profile'
                ],
                'type': 'exchange'
            },
            '櫃買中心資料': {
                'base_url': 'https://www.tpex.org.tw/',
                'data_urls': [
                    'https://www.tpex.org.tw/web/stock/',
                    'https://www.tpex.org.tw/web/stock/3insti/'
                ],
                'type': 'exchange'
            }
        }
        
        # 財經關鍵字
        self.financial_keywords = [
            'GDP', 'CPI', '失業率', '利率', '匯率', '通膨', '經濟成長',
            '股市', '債券', '外匯', '房地產', '貿易', '投資', '消費'
        ]
    
    def crawl_public_data(self, source_type='all'):
        """爬取公開資料"""
        all_data = []
        
        for source_name, source_info in self.public_sources.items():
            if source_type == 'all' or source_info['type'] == source_type:
                print(f"🔍 正在爬取 {source_name}...")
                
                try:
                    source_data = self._crawl_single_public_source(source_name, source_info)
                    all_data.extend(source_data)
                    print(f"   ✅ {source_name}: 找到 {len(source_data)} 筆資料")
                    
                except Exception as e:
                    print(f"   ❌ {source_name}: 爬取失敗 - {e}")
                
                time.sleep(random.uniform(1, 2))
        
        return all_data
    
    def _crawl_single_public_source(self, source_name, source_info):
        """爬取單一公開資料來源"""
        source_data = []
        
        for data_url in source_info['data_urls']:
            try:
                response = requests.get(data_url, headers=self.headers, timeout=15)
                response.encoding = 'utf-8'
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "html.parser")
                    
                    # 根據不同來源使用不同的解析策略
                    if 'cbc.gov.tw' in data_url:
                        data = self._parse_central_bank(soup, source_name, data_url)
                    elif 'mof.gov.tw' in data_url:
                        data = self._parse_finance_ministry(soup, source_name, data_url)
                    elif 'dgbas.gov.tw' in data_url:
                        data = self._parse_dgbas(soup, source_name, data_url)
                    elif 'twse.com.tw' in data_url:
                        data = self._parse_twse(soup, source_name, data_url)
                    elif 'tpex.org.tw' in data_url:
                        data = self._parse_tpex(soup, source_name, data_url)
                    else:
                        data = self._parse_generic_public(soup, source_name, data_url)
                    
                    source_data.extend(data)
                
            except Exception as e:
                print(f"     ⚠️ 訪問 {data_url} 失敗: {e}")
                continue
        
        return source_data
    
    def _parse_central_bank(self, soup, source_name, url):
        """解析央行資料"""
        data = []
        
        # 尋找統計資料連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if title and any(keyword in title for keyword in self.financial_keywords):
                data_item = {
                    'source': source_name,
                    'title': title,
                    'url': href if href.startswith("http") else f"https://www.cbc.gov.tw{href}",
                    'type': 'statistics',
                    'timestamp': time.time()
                }
                data.append(data_item)
        
        return data
    
    def _parse_finance_ministry(self, soup, source_name, url):
        """解析財政部資料"""
        data = []
        
        # 尋找統計資料連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if title and any(keyword in title for keyword in self.financial_keywords):
                data_item = {
                    'source': source_name,
                    'title': title,
                    'url': href if href.startswith("http") else f"https://www.mof.gov.tw{href}",
                    'type': 'statistics',
                    'timestamp': time.time()
                }
                data.append(data_item)
        
        return data
    
    def _parse_dgbas(self, soup, source_name, url):
        """解析主計總處資料"""
        data = []
        
        # 尋找統計資料連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if title and any(keyword in title for keyword in self.financial_keywords):
                data_item = {
                    'source': source_name,
                    'title': title,
                    'url': href if href.startswith("http") else f"https://www.dgbas.gov.tw{href}",
                    'type': 'statistics',
                    'timestamp': time.time()
                }
                data.append(data_item)
        
        return data
    
    def _parse_twse(self, soup, source_name, url):
        """解析證交所資料"""
        data = []
        
        # 尋找公開資訊連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if title and any(keyword in title for keyword in self.financial_keywords):
                data_item = {
                    'source': source_name,
                    'title': title,
                    'url': href if href.startswith("http") else f"https://www.twse.com.tw{href}",
                    'type': 'exchange_info',
                    'timestamp': time.time()
                }
                data.append(data_item)
        
        return data
    
    def _parse_tpex(self, soup, source_name, url):
        """解析櫃買中心資料"""
        data = []
        
        # 尋找公開資訊連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if title and any(keyword in title for keyword in self.financial_keywords):
                data_item = {
                    'source': source_name,
                    'title': title,
                    'url': href if href.startswith("http") else f"https://www.tpex.org.tw{href}",
                    'type': 'exchange_info',
                    'timestamp': time.time()
                }
                data.append(data_item)
        
        return data
    
    def _parse_generic_public(self, soup, source_name, url):
        """通用公開資料解析方法"""
        data = []
        
        # 尋找所有連結
        links = soup.find_all("a", href=True)
        
        for link in links:
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if title and len(title) > 5:
                if any(keyword in title for keyword in self.financial_keywords):
                    data_item = {
                        'source': source_name,
                        'title': title,
                        'url': href if href.startswith("http") else href,
                        'type': 'public_info',
                        'timestamp': time.time()
                    }
                    data.append(data_item)
        
        return data
    
    def display_data(self, data_list):
        """顯示資料結果"""
        if not data_list:
            print("❌ 沒有找到相關資料")
            return
        
        print(f"\n" + "=" * 80)
        print(f"📊 公開資料結果統計:")
        print(f"✅ 找到 {len(data_list)} 筆相關資料")
        print("=" * 80)
        
        # 按來源分組顯示
        source_groups = {}
        for item in data_list:
            source = item['source']
            if source not in source_groups:
                source_groups[source] = []
            source_groups[source].append(item)
        
        for source, items in source_groups.items():
            print(f"\n📊 {source} ({len(items)} 筆):")
            print("-" * 60)
            
            for i, item in enumerate(items, 1):
                print(f"{i}. {item['title']}")
                print(f"   類型: {item['type']}")
                print(f"   連結: {item['url']}")
                print()
    
    def save_to_json(self, data_list, filename=None):
        """將資料儲存為 JSON 檔案"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"public_data_{timestamp}.json"
        
        try:
            save_data = {
                'crawl_time': datetime.now().isoformat(),
                'total_count': len(data_list),
                'data': data_list
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            print(f"💾 資料已儲存至: {filename}")
            
        except Exception as e:
            print(f"❌ 儲存檔案失敗: {e}")

def main():
    """主程式"""
    print("📊 公開資料爬蟲")
    print("=" * 60)
    print("專門爬取政府公開資料和穩定財經來源")
    print("=" * 60)
    
    crawler = PublicDataCrawler()
    
    print("\n🔍 可用的資料來源:")
    for source_name, source_info in crawler.public_sources.items():
        print(f"   {source_name} ({source_info['type']})")
    
    source_type = input("\n請選擇資料來源類型 (government/exchange/all, 預設: all): ").strip()
    if not source_type:
        source_type = 'all'
    
    print(f"\n🔍 搜尋參數:")
    print(f"   資料來源類型: {source_type}")
    print("=" * 60)
    
    # 執行爬蟲
    data_list = crawler.crawl_public_data(source_type)
    
    # 顯示結果
    crawler.display_data(data_list)
    
    # 詢問是否儲存
    if data_list:
        save_choice = input("\n💾 是否要儲存結果到 JSON 檔案? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes', '是']:
            crawler.save_to_json(data_list)
    
    print(f"\n🎉 爬蟲完成！共找到 {len(data_list)} 筆公開資料")

if __name__ == "__main__":
    main()


