import requests
from curl_cffi import requests as cffi_requests
import time

def search_dcard(keyword, limit=10):
    # Dcard API
    url = f"https://www.dcard.tw/service/api/v2/search/posts?query={keyword}&limit={limit}"
    
    print(f"正在搜尋 Dcard，關鍵字: {keyword} ...")
    
    try:
        # 使用 curl_cffi 模擬真實瀏覽器指紋 (impersonate="chrome")
        response = cffi_requests.get(url, impersonate="chrome110", timeout=10)
        
        if response.status_code != 200:
            print(f"連線失敗: {response.status_code}")
            print(f"錯誤內容: {response.text[:100]}...") 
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
