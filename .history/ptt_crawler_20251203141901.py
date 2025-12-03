import requests
from bs4 import BeautifulSoup
import time

def get_article_time(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36', 
        'Cookie': 'over18=1'
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # PTT meta lines: Author, Title, Time
            # 通常時間是在最後一個 .article-meta-value (但有時候格式會跑掉)
            metas = soup.find_all('span', class_='article-meta-value')
            if metas and len(metas) >= 4:
                return metas[3].text 
            return "N/A"
    except:
        return "N/A"
    return "N/A"

def search_ptt(keyword, board='Gossiping', limit=10):
    base_url = 'https://www.ptt.cc'
    url = f'{base_url}/bbs/{board}/search'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36', 
        'Cookie': 'over18=1'
    }
    
    print(f"正在搜尋 PTT {board} 版，關鍵字: {keyword} ...")
    
    try:
        # 使用 params 讓 requests 自動處理中文編碼
        response = requests.get(url, params={'q': keyword}, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"連線失敗: {response.status_code}")
            return []

        soup = BeautifulSoup(response.text, 'html.parser')
        divs = soup.find_all('div', class_='r-ent')
        
        if not divs:
            print("找不到相關文章。可能是關鍵字無結果，或是被 PTT 擋住了。")
            return []
            
        print(f"找到 {len(divs)} 篇相關文章，正在讀取詳細時間...")
        
        count = 0
        results = []
        
        for div in divs:
            if count >= limit:
                break
                
            # 標題 & 連結
            title_div = div.find('div', class_='title')
            if not title_div or not title_div.a:
                continue # Deleted article
                
            title = title_div.a.text.strip()
            link = base_url + title_div.a['href']
            
            # 推文數
            nrec_div = div.find('div', class_='nrec')
            push_count = nrec_div.text.strip() if nrec_div else "0"
            if not push_count: push_count = "0"
            
            # 為了抓準確時間，需要進去內文
            full_time = get_article_time(link)
            
            results.append({
                'title': title,
                'push': push_count,
                'time': full_time,
                'link': link
            })
            count += 1
            # 禮貌性延遲，避免被擋
            time.sleep(0.2) 
            
        return results

    except Exception as e:
        print(f"發生錯誤: {e}")
        return []

if __name__ == "__main__":
    print("=== PTT 爬蟲小工具 ===")
    print("輸入 'q' 或 'quit' 可以離開程式。\n")

    while True:
        try:
            kw = input("請輸入要搜尋的關鍵字: ").strip()
            
            if kw.lower() in ['q', 'quit', 'exit']:
                print("再見！")
                break
                
            if not kw:
                print("關鍵字不能為空")
                continue
                
            data = search_ptt(kw)
            
            print(f"\n=== 搜尋結果 (前 {len(data)} 筆) ===")
            for item in data:
                print(f"日期: {item['time']}")
                print(f"推文: {item['push']}")
                print(f"標題: {item['title']}")
                print(f"連結: {item['link']}")
                print("-" * 30)
            print("\n") # 空一行比較好讀
            
        except KeyboardInterrupt:
            print("\n程式中斷，再見！")
            break
        except Exception as e:
            print(f"發生錯誤: {e}")
