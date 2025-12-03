import jieba
from collections import Counter
from ptt_crawler import search_ptt
import sys

# 設定停用詞 (可以自己擴充)
# 這些詞在統計時會被忽略，因為它們通常沒有太大的分析價值
STOP_WORDS = {
    '的', '了', '和', '是', '就', '都', '而', '及', '與', '著',
    '或', '一個', '沒有', '我們', '你們', '他們', '這個', '那個',
    '因為', '所以', '但是', '如果', '雖然', '問卦', '卦', 'Re', 'FW',
    '新聞', '爆卦', '討論', '心得', '標題', '時間', '作者', '看板',
    '有沒有', '什麼', '怎麼', '八卦', '現在', '其實', '可以', '知道',
    '覺得', '看到', '出來', '時候', '感覺', '比較', '真的', '這樣',
    '還是', '還有', '那些', '這些', '只是', '不要', '自己', '已經',
    '為什麼', '為何', '如何', '大家', '可能', '不過', '應該'
}

def analyze_titles(keyword, limit=50):
    # 1. 爬取資料
    # 為了要有統計意義，我們這次抓多一點，預設 50 篇
    print(f"正在爬取 '{keyword}' 相關的 PTT 文章標題 (預設 {limit} 篇)...")
    
    # 呼叫我們之前寫好的爬蟲 (search_ptt)
    articles = search_ptt(keyword, limit=limit)
    
    if not articles:
        print("沒有抓到資料，結束分析。")
        return

    print(f"\n成功抓取 {len(articles)} 篇文章，開始進行斷詞分析...\n")

    # 2. 斷詞與統計
    all_words = []
    
    for article in articles:
        title = article['title']
        # 使用 jieba 進行斷詞 (cut_all=False 代表精確模式，適合文本分析)
        words = jieba.cut(title, cut_all=False)
        
        for w in words:
            w = w.strip()
            # 過濾規則：
            # 1. 長度大於 1 (過濾掉單字，如 "我", "你")
            # 2. 不在停用詞清單中
            # 3. 不是搜尋的關鍵字本身 (不然它一定是第一名)
            if len(w) > 1 and w not in STOP_WORDS and w != keyword:
                all_words.append(w)

    # 3. 計算詞頻
    word_counts = Counter(all_words)
    
    # 4. 顯示前 10 名熱門關鍵字
    top_keywords = word_counts.most_common(10)
    
    print(f"=== '{keyword}' 相關話題的熱門關鍵字 TOP 10 ===")
    # 格式化輸出
    print(f"{'排名':<5} {'關鍵字':<15} {'出現次數':<10}")
    print("-" * 40)
    
    for i, (word, count) in enumerate(top_keywords, 1):
        # 處理中文字串對齊問題 (簡單解法)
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
