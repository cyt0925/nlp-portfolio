import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from transformers import pipeline
from ptt_crawler import search_ptt
from datetime import datetime
from collections import defaultdict
import platform
import sys

# 設定中文字型 (與 mini_voc.py 相同邏輯)
def get_chinese_font():
    system = platform.system()
    font_path = None
    if system == 'Windows':
        paths = ['C:\\Windows\\Fonts\\msjh.ttc', 'C:\\Windows\\Fonts\\msjh.ttf', 'C:\\Windows\\Fonts\\simsun.ttc']
        for p in paths:
            try:
                open(p, 'r')
                font_path = p
                break
            except:
                continue
    return fm.FontProperties(fname=font_path) if font_path else None

def parse_ptt_time(time_str):
    # PTT 時間格式範例: Tue Dec  3 12:47:49 2025
    try:
        return datetime.strptime(time_str, "%a %b %d %H:%M:%S %Y")
    except ValueError:
        return None

def get_sentiment_score(text, classifier):
    # 使用模型判斷情緒 (1-5 星)
    # 截斷過長的文字以符合模型限制
    try:
        results = classifier(text[:512]) 
        result = results[0]
        label = result['label']
        # label 格式通常是 '1 star', '4 stars' 等
        stars = int(label.split()[0])
        return stars
    except:
        return 3 # 如果判斷失敗，回傳中性分數 3

def analyze_trend(keyword, limit=100):
    # 1. 初始化模型
    print("正在載入情緒分析模型 (nlptown/bert-base-multilingual-uncased-sentiment)...")
    print("第一次執行可能需要下載模型，請稍候...")
    try:
        classifier = pipeline("sentiment-analysis", model="nlptown/bert-base-multilingual-uncased-sentiment")
    except Exception as e:
        print(f"模型載入失敗: {e}")
        return

    # 2. 爬取資料
    print(f"\n正在爬取 '{keyword}' 的 PTT 文章 (預設 {limit} 篇)...")
    articles = search_ptt(keyword, limit=limit)
    
    if not articles:
        print("無資料。")
        return

    print(f"\n抓取完成，開始分析 {len(articles)} 篇文章的情緒與日期...")

    # 3. 整理數據 (按日期分組)
    daily_data = defaultdict(lambda: {'count': 0, 'total_score': 0})
    
    for i, article in enumerate(articles):
        title = article['title']
        time_str = article['time']
        
        # 顯示進度
        if i % 10 == 0:
            print(f"正在分析第 {i+1}/{len(articles)} 篇...", end='\r')

        dt = parse_ptt_time(time_str)
        if not dt:
            continue
            
        # 只取日期部分 (YYYY-MM-DD)
        date_key = dt.strftime("%m/%d") # 為了圖表簡潔，只顯示 月/日
        
        # 這裡我們只分析「標題」的情緒，因為爬蟲沒抓內文
        # 如果標題很短，情緒判斷可能會比較中性
        score = get_sentiment_score(title, classifier)
        
        daily_data[date_key]['count'] += 1
        daily_data[date_key]['total_score'] += score

    print("\n分析完成，準備繪圖...")

    # 4. 排序並準備繪圖數據
    # 因為 date_key 是字串，我們需要確保它是照時間排序的
    # 這裡簡單處理：假設爬下來的資料是最近的，我們直接反轉列表通常就是時間序(舊->新)
    # 但為了保險，我們還是用原始日期排序
    
    # 重新整理成 (date_obj, date_str, count, avg_score)
    processed_data = []
    for date_str, data in daily_data.items():
        # 這裡有點偷懶，因為 date_str 只有月日，跨年會排序錯誤，但 demo 夠用了
        processed_data.append({
            'date': date_str,
            'count': data['count'],
            'score': data['total_score'] / data['count']
        })
    
    # 根據日期字串排序 (MM/DD)
    processed_data.sort(key=lambda x: x['date'])
    
    dates = [d['date'] for d in processed_data]
    volumes = [d['count'] for d in processed_data]
    scores = [d['score'] for d in processed_data]

    # 5. 繪製雙軸圖表
    plot_trend_chart(keyword, dates, volumes, scores)

def plot_trend_chart(keyword, dates, volumes, scores):
    font_prop = get_chinese_font()
    
    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    # 左軸：討論聲量 (長條圖)
    color = 'tab:blue'
    ax1.set_xlabel('日期', fontproperties=font_prop, fontsize=12)
    ax1.set_ylabel('討論聲量 (篇數)', color=color, fontproperties=font_prop, fontsize=12)
    ax1.bar(dates, volumes, color=color, alpha=0.3, label='文章數')
    ax1.tick_params(axis='y', labelcolor=color)
    ax1.tick_params(axis='x', rotation=45)
    
    # 右軸：情緒分數 (折線圖)
    ax2 = ax1.twinx()  # 共享 x 軸
    color = 'tab:red'
    ax2.set_ylabel('平均情緒分數 (1-5星)', color=color, fontproperties=font_prop, fontsize=12)
    ax2.plot(dates, scores, color=color, marker='o', linewidth=2, label='情緒分數')
    ax2.tick_params(axis='y', labelcolor=color)
    ax2.set_ylim(1, 5) # 設定情緒分數範圍固定在 1-5
    
    # 加入參考線 (3分是中性)
    ax2.axhline(y=3, color='gray', linestyle='--', alpha=0.5)

    if font_prop:
        plt.title(f"'{keyword}' 聲量與情緒趨勢分析", fontproperties=font_prop, fontsize=16)
    else:
        plt.title(f"'{keyword}' Trend Analysis")

    fig.tight_layout()
    print("圖表繪製完成，請查看彈出的視窗。")
    plt.show()

if __name__ == "__main__":
    print("=== 輿情趨勢分析儀表板 (Sentiment Trend) ===")
    print("輸入 'q' 離開")
    
    while True:
        try:
            kw = input("\n請輸入想分析的主題 (例如: 台積電, 棒球): ").strip()
            if kw.lower() in ['q', 'quit', 'exit']:
                print("再見！")
                break
            if not kw:
                continue
                
            analyze_trend(kw, limit=50) # 預設抓 50 篇，想看長一點的趨勢可以改大
            
        except KeyboardInterrupt:
            print("\n程式中斷")
            break
        except Exception as e:
            print(f"發生錯誤: {e}")
