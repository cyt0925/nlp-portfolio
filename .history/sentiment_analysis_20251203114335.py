from transformers import pipeline
import sys

def main():
    print("正在初始化模型，請稍候... (第一次執行需要下載模型檔案)")
    
    # 使用支援多語言的情緒分析模型
    # lxyuan/distilbert-base-multilingual-cased-sentiments-student 支援英文、中文等多種語言
    try:
        classifier = pipeline("sentiment-analysis", model="lxyuan/distilbert-base-multilingual-cased-sentiments-student")
    except Exception as e:
        print(f"模型載入失敗: {e}")
        print("請確認已安裝必要的套件: pip install -r requirements.txt")
        return

    print("\n=== 文字情緒判斷小程式 (Transformers) ===")
    print("支援中文、英文等語言。")
    print("輸入 'q' 或 'quit' 可以離開程式。\n")

    while True:
        try:
            user_text = input("請輸入一段文字: ").strip()
            
            if user_text.lower() in ['q', 'quit', 'exit']:
                print("再見！")
                break
            
            if not user_text:
                continue

            # 進行分析
            results = classifier(user_text)
            
            # 顯示結果
            for result in results:
                label = result['label']
                score = result['score']
                
                # 將標籤轉換為更易讀的文字
                sentiment = "正面 (Positive)" if label == "positive" else "負面 (Negative)"
                if label == "neutral": sentiment = "中性 (Neutral)" # 有些模型會有 neutral
                
                print(f"分析結果: {sentiment}")
                print(f"信心指數: {score:.4f}")
                print("-" * 30)

        except KeyboardInterrupt:
            print("\n程式中斷，再見！")
            break
        except Exception as e:
            print(f"發生錯誤: {e}")

if __name__ == "__main__":
    main()
