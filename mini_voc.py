import jieba
from collections import Counter
from ptt_crawler import search_ptt
import requests
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import platform
import sys
import os

# 設定停用詞
STOP_WORDS = {
    '的', '了', '和', '是', '就', '都', '而', '及', '與', '著',
    '或', '一個', '沒有', '我們', '你們', '他們', '這個', '那個',
    '因為', '所以', '但是', '如果', '雖然', '問卦', '卦', 'Re', 'FW',
    '新聞', '爆卦', '討論', '心得', '標題', '時間', '作者', '看板',
    '有沒有', '什麼', '怎麼', '八卦', '現在', '其實', '可以', '知道',
    '覺得', '看到', '出來', '時候', '感覺', '比較', '真的', '這樣',
    '還是', '還有', '那些', '這些', '只是', '不要', '自己', '已經',
    '為什麼', '為何', '如何', '大家', '可能', '不過', '應該', '報導',
    '表示', '指出', '今日', '今天', '台灣', '台北', '記者', '文章',
    '內容', '連結', '網址', '分享', '關於', '問題', '請教', '回應',
    '曝光', '網友', '引發', '關注', '認為', '透露', '發現', '出現'
}

def load_custom_dict():
    """
    載入自定義字典
    """
    dict_path = 'user_dict.txt'
    if os.path.exists(dict_path):
        jieba.load_userdict(dict_path)
        print(f"已載入自定義字典: {dict_path}")
    else:
        print("未找到自定義字典 user_dict.txt，將使用預設斷詞模式。")

def search_news(keyword, limit=20):
    """
    簡單爬取 Google News (透過 RSS)
    """
    print(f"正在搜尋 Google News: {keyword} ...")
    url = f"https://news.google.com/rss/search?q={keyword}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'xml')
            items = soup.find_all('item')
            
            results = []
            for item in items[:limit]:
                title = item.title.text
                if ' - ' in title:
                    title = title.rsplit(' - ', 1)[0]
                results.append(title)
            return results
    except Exception as e:
        print(f"Google News 爬取失敗: {e}")
        return []
    return []

def get_chinese_font():
    """
    設定中文字型，避免 matplotlib 顯示亂碼
    """
    system = platform.system()
    font_path = None
    
    if system == 'Windows':
        # 嘗試常見的 Windows 中文字型
        paths = [
            'C:\\Windows\\Fonts\\msjh.ttc', # 微軟正黑體
            'C:\\Windows\\Fonts\\msjh.ttf',
            'C:\\Windows\\Fonts\\simsun.ttc', # 新細明體
        ]
        for p in paths:
            try:
                open(p, 'r') # 測試檔案是否存在
                font_path = p
                break
            except:
                continue
    
    if font_path:
        return fm.FontProperties(fname=font_path)
    else:
        # 如果找不到，回傳 None，讓 matplotlib 用預設 (可能會亂碼)
        return None

def plot_bar_chart(keywords, counts, title):
    font_prop = get_chinese_font()
    
    plt.figure(figsize=(12, 6))
    
    # 繪製長條圖
    bars = plt.bar(keywords, counts, color='#4a90e2', alpha=0.8)
    
    # 在柱狀圖上方顯示數值
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{height}',
                ha='center', va='bottom')

    if font_prop:
        plt.title(f"'{title}' 產業輿情關鍵字 Top 20", fontproperties=font_prop, fontsize=16)
        plt.xlabel('關鍵字', fontproperties=font_prop, fontsize=12)
        plt.ylabel('出現次數', fontproperties=font_prop, fontsize=12)
        plt.xticks(rotation=45, fontproperties=font_prop)
        # 設定 y 軸標籤字型，避免亂碼
        plt.yticks(fontproperties=font_prop)
    else:
        print("警告: 找不到中文字型，圖表文字可能無法正確顯示。")
        plt.title(f"'{title}' Top 20 Keywords")
        
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    plt.tight_layout()
    print("圖表繪製完成，請查看彈出的視窗。")
    plt.show()

def run_voc_analysis(keyword, limit=50):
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

    print(f"\n總共抓取 {len(all_titles)} 筆標題，開始進行斷詞分析...\n")

    # 3. 斷詞與統計
    all_words = []
    
    for title in all_titles:
        words = jieba.cut(title, cut_all=False)
        for w in words:
            w = w.strip()
            if len(w) > 1 and w not in STOP_WORDS and w != keyword:
                all_words.append(w)

    # 4. 計算詞頻並取 Top 20
    word_counts = Counter(all_words)
    top_keywords = word_counts.most_common(20)
    
    if not top_keywords:
        print("分析結果為空 (可能都被停用詞過濾掉了)。")
        return

    print(f"=== '{keyword}' 相關話題的熱門關鍵字 TOP 20 ===")
    print(f"{'排名':<5} {'關鍵字':<15} {'出現次數':<10}")
    print("-" * 40)
    
    keywords = []
    counts = []
    
    for i, (word, count) in enumerate(top_keywords, 1):
        print(f"No.{i:<4} {word:<15} {count:<10}")
        keywords.append(word)
        counts.append(count)
        
    print("-" * 40)
    
    # 5. 畫圖
    plot_bar_chart(keywords, counts, keyword)

if __name__ == "__main__":
    jieba.setLogLevel(20)
    
    # 程式啟動時載入字典
    load_custom_dict()
    
    print("=== 迷你 VOC+ (輿情分析系統) ===")
    print("輸入 'q' 離開")
    
    while True:
        try:
            kw = input("\n請輸入想分析的產業或主題 (例如: 半導體, 電動車, 房地產): ").strip()
            if kw.lower() in ['q', 'quit', 'exit']:
                print("再見！")
                break
            if not kw:
                continue
                
            run_voc_analysis(kw)
            
        except KeyboardInterrupt:
            print("\n程式中斷")
            break
        except Exception as e:
            print(f"發生錯誤: {e}")
