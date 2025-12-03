from transformers import pipeline
import sys

def main():
    print("正在初始化模型，請稍候... (第一次執行需要下載模型檔案)")
    
    # 使用支援多語言的情緒分析模型
    # 改用 nlptown/bert-base-multilingual-uncased-sentiment
    # 這個模型會給出 1-5 顆星的評分，對於語意理解可能比較準確一點
    model_name = "nlptown/bert-base-multilingual-uncased-sentiment"
    
    try:
        print(f"正在載入模型: {model_name}")
        classifier = pipeline("sentiment-analysis", model=model_name)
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
                
                # 處理 nlptown 模型的輸出 (1 star 到 5 stars)
                if 'star' in label:
                    try:
                        stars = int(label.split()[0])
                        if stars >= 4:
                            sentiment = f"正面 (Positive) - {stars} 顆星"
                        elif stars <= 2:
                            sentiment = f"負面 (Negative) - {stars} 顆星"
                        else:
                            sentiment = f"中性 (Neutral) - {stars} 顆星"
                    except:
                        sentiment = label
                else:
                    # 處理一般 positive/negative 標籤
                    sentiment = "正面 (Positive)" if label.lower() == "positive" else "負面 (Negative)"
                    if label.lower() == "neutral": sentiment = "中性 (Neutral)"
                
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
