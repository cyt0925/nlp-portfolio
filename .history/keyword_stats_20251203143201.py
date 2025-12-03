import jieba
from collections import Counter
from ptt_crawler import search_ptt
import requests
from bs4 import BeautifulSoup
import sys

# 設定停用詞 (可以自己擴充)
STOP_WORDS = {
    '的', '了', '和', '是', '就', '都', '而', '及', '與', '著',
    '或', '一個', '沒有', '我們', '你們', '他們', '這個', '那個',
    '因為', '所以', '但是', '如果', '雖然', '問卦', '卦', 'Re', 'FW',
    '新聞', '爆卦', '討論', '心得', '標題', '時間', '作者', '看板',
    '有沒有', '什麼', '怎麼', '八卦', '現在', '其實', '可以', '知道',
    '覺得', '看到', '出來', '時候', '感覺', '比較', '真的', '這樣',
    '還是', '還有', '那些', '這些', '只是', '不要', '自己', '已經',
    '為什麼', '為何', '如何', '大家', '可能', '不過', '應該', '報導',
    '表示', '指出', '今日', '今天', '台灣', '台北', '記者'
}

def search_news(keyword, limit=20):
    """
    簡單爬取 Google News (透過 RSS)
    """
    print(f"正在搜尋 Google News: {keyword} ...")
    # Google News RSS Feed (台灣版)
    url = f"https://news.google.com/rss/search?q={keyword}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'xml') # RSS 是 XML 格式
            items = soup.find_all('item')
            
            results = []
            for item in items[:limit]:
                title = item.title.text
                # Google News 標題通常是 "標題 - 媒體名稱"，我們把媒體名稱去掉比較乾淨
                if ' - ' in title:
                    title = title.rsplit(' - ', 1)[0]
                results.append(title)
            return results
    except Exception as e:
        print(f"Google News 爬取失敗: {e}")
        return []
    return []

def analyze_titles(keyword, limit=50):
    all_titles = []
    
    # 1. 爬取 PTT
    print(f"正在爬取 '{keyword}' 相關的 PTT 文章...")
    ptt_data = search_ptt(keyword, limit=limit)
    if ptt_data:
        all_titles.extend([item['title'] for item in ptt_data])
        
    # 2. 爬取 Google News
    news_titles = search_news(keyword, limit=limit)
    if news_titles:
        all_titles.extend(news_titles)
        print(f"抓到 {len(news_titles)} 則新聞標題")

    if not all_titles:
        print("沒有抓到任何資料，結束分析。")
        return

    print(f"\n總共抓取 {len(all_titles)} 筆標題 (PTT + 新聞)，開始進行斷詞分析...\n")

    # 3. 斷詞與統計
    all_words = []
    
    for title in all_titles:
        # 使用 jieba 進行斷詞
        words = jieba.cut(title, cut_all=False)
        
        for w in words:
            w = w.strip()
            if len(w) > 1 and w not in STOP_WORDS and w != keyword:
                all_words.append(w)

    # 4. 計算詞頻
    word_counts = Counter(all_words)
    
    # 5. 顯示前 10 名熱門關鍵字
    top_keywords = word_counts.most_common(10)
    
    print(f"=== '{keyword}' 相關話題的熱門關鍵字 TOP 10 ===")
    print(f"{'排名':<5} {'關鍵字':<15} {'出現次數':<10}")
    print("-" * 40)
    
    for i, (word, count) in enumerate(top_keywords, 1):
        print(f"No.{i:<4} {word:<15} {count:<10}")
        
    print("-" * 40)

if __name__ == "__main__":
    # 讓 jieba 安靜一點，不要印出載入字典的訊息
    jieba.setLogLevel(20)
    
    print("=== PTT 熱門關鍵字統計工具 ===")
    print("輸入 'q' 離開")
    
    while True:
        try:
            kw = input("\n請輸入想分析的主題 (例如: 台積電, 棒球, 柯文哲): ").strip()
            if kw.lower() in ['q', 'quit', 'exit']:
                print("再見！")
                break
            if not kw:
                continue
                
            analyze_titles(kw)
            
        except KeyboardInterrupt:
            print("\n程式中斷")
            break
        except Exception as e:
            print(f"發生錯誤: {e}")
