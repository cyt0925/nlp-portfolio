import requests
from curl_cffi import requests as cffi_requests
import time

def search_dcard(keyword, limit=10):
    # Dcard API
    url = f"https://www.dcard.tw/service/api/v2/search/posts?query={keyword}&limit={limit}"
    
    print(f"正在搜尋 Dcard，關鍵字: {keyword} ...")
    
    try:
        # 嘗試不同的瀏覽器指紋
        # Dcard 的防護非常嚴格，如果 chrome110 失敗，可以嘗試 safari15_3 或 edge101
        print("嘗試連線中 (使用 Safari 指紋)...")
        response = cffi_requests.get(
            url, 
            impersonate="safari15_5", 
            headers={
                "Referer": "https://www.dcard.tw/",
                "Origin": "https://www.dcard.tw"
            },
            timeout=15
        )
        
        if response.status_code != 200:
            print(f"連線失敗: {response.status_code}")
            # 如果 Safari 失敗，嘗試 Edge
            print("嘗試切換為 Edge 指紋...")
            response = cffi_requests.get(
                url, 
                impersonate="edge101",
                headers={
                    "Referer": "https://www.dcard.tw/",
                },
                timeout=15
            )
            
        if response.status_code != 200:
            print(f"還是失敗: {response.status_code}")
            print("Dcard 目前的防火牆可能擋住了所有爬蟲請求。")
            return []

        posts = response.json()
        results = []
        
        for post in posts:
            title = post.get('title', '')
            excerpt = post.get('excerpt', '')
            like_count = post.get('likeCount', 0)
            comment_count = post.get('commentCount', 0)
            created_at = post.get('createdAt', '')
            post_id = post.get('id')
            link = f"https://www.dcard.tw/f/{post.get('forumAlias')}/p/{post_id}"
            
            results.append({
                'title': title,
                'excerpt': excerpt,
                'like': like_count,
                'comment': comment_count,
                'time': created_at,
                'link': link
            })
            
        return results

    except Exception as e:
        print(f"發生錯誤: {e}")
        return []

if __name__ == "__main__":
    kw = input("請輸入要搜尋的關鍵字: ")
    if kw:
        data = search_dcard(kw)
        print(f"\n=== Dcard 搜尋結果 (前 {len(data)} 筆) ===")
        for item in data:
            print(f"時間: {item['time']}")
            print(f"愛心: {item['like']} | 留言: {item['comment']}")
            print(f"標題: {item['title']}")
            print(f"連結: {item['link']}")
            print("-" * 30)
