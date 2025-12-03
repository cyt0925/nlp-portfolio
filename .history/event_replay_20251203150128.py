from ptt_crawler import search_ptt
from datetime import datetime
import sys

def parse_ptt_time(time_str):
    try:
        return datetime.strptime(time_str, "%a %b %d %H:%M:%S %Y")
    except ValueError:
        return None

def check_date_events(keyword, target_date_str):
    # target_date_str 格式: "12/01"
    print(f"正在搜尋 '{keyword}' 相關的 PTT 文章...")
    # 為了確保能抓到那天的資料，我們抓多一點
    articles = search_ptt(keyword, limit=100)
    
    if not articles:
        print("無資料。")
        return

    print(f"\n=== {target_date_str} '{keyword}' 相關討論標題 ===")
    
    found_count = 0
    for article in articles:
        time_str = article['time']
        dt = parse_ptt_time(time_str)
        
        if not dt:
            continue
            
        # 格式化成 MM/DD 來比對
        article_date = dt.strftime("%m/%d")
        
        if article_date == target_date_str:
            print(f"[{article['push']}] {article['title']}")
            found_count += 1
            
    if found_count == 0:
        print(f"在最近 100 篇中，沒有找到 {target_date_str} 的文章。")
        print("可能文章太舊了，或是日期格式輸入錯誤 (請用 MM/DD，如 12/01)。")
    else:
        print(f"\n共找到 {found_count} 篇。")

if __name__ == "__main__":
    print("=== 歷史事件回放工具 ===")
    
    kw = input("請輸入剛剛搜尋的關鍵字 (例如: 棒球): ").strip()
    date_str = input("請輸入想查詢的日期 (格式 MM/DD，例如 12/01): ").strip()
    
    if kw and date_str:
        check_date_events(kw, date_str)
    else:
        print("輸入不完整，程式結束。")
