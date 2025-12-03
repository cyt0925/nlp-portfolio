import os
import json
from openai import OpenAI
import sys

def analyze_comment(client, text):
    # 設計 Prompt：要求 AI 扮演分析師，並強制回傳 JSON 格式
    # 優化版 Prompt：加強對「潛在情緒」與「行為暗示」的解讀能力
    prompt = f"""
    你是一個高階的語意分析專家，擅長讀懂文字背後的潛在情緒 (Subtext)。請分析以下留言：
    
    留言內容："{text}"
    
    請執行以下任務：
    1. 判斷情緒 (Positive, Negative, Neutral)。
       - 注意：不要只看關鍵字。請分析行為背後的感受。
       - 例如：「笑得很大聲」、「默默吸鼻子(感動)」應視為 Positive (投入/有感)。
       - 例如：「等很久」、「臉很臭」應視為 Negative。
       - 只有完全客觀的陳述才算 Neutral。
    2. 提取關鍵標籤 (Tags)：
       - 如果是負面，列出抱怨點 (如 ["出餐慢"])。
       - 如果是正面，列出優點或體驗 (如 ["劇情感人", "互動溫馨"])。
    3. 提供一個簡短的摘要。
    
    請務必只回傳標準的 JSON 格式，不要有其他文字。格式如下：
    {{
        "sentiment": "情緒",
        "tags": ["標籤1", "標籤2"],
        "summary": "摘要"
    }}
    """
    
    try:
        # 使用 GPT-3.5-turbo 模型 (便宜且快速)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that outputs JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3, # 降低隨機性，讓輸出格式更穩定
        )
        
        content = response.choices[0].message.content
        
        # 清理可能出現的 Markdown 標記 (```json ... ```)
        content = content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        return json.loads(content.strip())
        
    except Exception as e:
        return {"error": str(e)}

def main():
    print("=== AI 客訴分析小幫手 (OpenAI 版) ===")
    print("這個工具會使用 OpenAI API 來自動分析留言情緒並標記重點。")
    
    # 嘗試從環境變數讀取 Key，如果沒有就請使用者輸入
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("\n注意：此程式需要 OpenAI API Key 才能運作。")
        api_key = input("請輸入您的 OpenAI API Key (sk-...): ").strip()
    
    if not api_key:
        print("沒有 API Key 無法連線喔！程式結束。")
        return

    try:
        client = OpenAI(api_key=api_key)
    except Exception as e:
        print(f"初始化失敗: {e}")
        return

    print("\n系統準備完成！請輸入客戶留言 (輸入 'q' 離開)")
    print("-" * 50)
    
    while True:
        try:
            user_input = input("\n請輸入留言: ").strip()
            
            if user_input.lower() in ['q', 'quit', 'exit']:
                print("再見！")
                break
                
            if not user_input:
                continue
                
            print("🤖 AI 正在分析中...", end="\r")
            result = analyze_comment(client, user_input)
            
            # 清除 "AI 正在分析中..." 的提示
            print(" " * 20, end="\r")
            
            if "error" in result:
                print(f"❌ 發生錯誤: {result['error']}")
                if "401" in str(result['error']):
                    print("提示: 可能是 API Key 錯誤或過期了。")
            else:
                # 根據情緒顯示不同顏色的符號 (簡單版)
                sentiment = result.get('sentiment', 'Neutral')
                icon = "😐"
                if "Positive" in sentiment: icon = "😊"
                if "Negative" in sentiment: icon = "😡"
                
                print(f"\n--- 📊 分析報告 ---")
                print(f"情緒判斷: {icon} {sentiment}")
                
                tags = result.get('tags', [])
                tag_str = ", ".join([f"[{t}]" for t in tags])
                print(f"關鍵標籤: {tag_str}")
                
                print(f"內容摘要: {result.get('summary')}")
                print("-" * 20)
                
        except KeyboardInterrupt:
            print("\n程式中斷")
            break
        except Exception as e:
            print(f"發生未預期的錯誤: {e}")

if __name__ == "__main__":
    main()
