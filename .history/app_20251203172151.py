from flask import Flask, render_template, request, jsonify
import jieba
from collections import Counter, defaultdict
from datetime import datetime
import os
import json
from transformers import pipeline

# 引用我們之前寫的爬蟲
from ptt_crawler import search_ptt
# from dcard_crawler import search_dcard (已移除)

app = Flask(__name__)

# --- 全域變數與模型初始化 ---
print("正在初始化 Flask 伺服器...")

# 1. 載入 Jieba 字典
if os.path.exists('user_dict.txt'):
    jieba.load_userdict('user_dict.txt')

# 2. 設定停用詞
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

# 3. 預載入模型
sentiment_pipeline = None
trend_pipeline = None

def get_sentiment_model():
    global sentiment_pipeline
    if sentiment_pipeline is None:
        print("Loading Sentiment Model...", flush=True)
        try:
            # 改用專門的中文模型 (JD 評論數據集訓練)
            # uer/roberta-base-finetuned-jd-binary-chinese
            sentiment_pipeline = pipeline("sentiment-analysis", model="uer/roberta-base-finetuned-jd-binary-chinese")
            print("Sentiment Model Loaded!", flush=True)
        except Exception as e:
            print(f"Failed to load sentiment model: {e}", flush=True)
            raise e
    return sentiment_pipeline

def get_trend_model():
    global trend_pipeline
    if trend_pipeline is None:
        print("Loading Trend Model...", flush=True)
        try:
            # 使用 5 星評分模型做趨勢分析
            trend_pipeline = pipeline("sentiment-analysis", model="nlptown/bert-base-multilingual-uncased-sentiment")
            print("Trend Model Loaded!", flush=True)
        except Exception as e:
            print(f"Failed to load trend model: {e}", flush=True)
            raise e
    return trend_pipeline

# 在啟動前先嘗試載入模型，避免第一次請求超時
# 注意：這會增加啟動時間
try:
    print("Pre-loading models...", flush=True)
    get_sentiment_model()
    # get_trend_model() # 趨勢模型比較大，先不預載，等到要用再載
except Exception as e:
    print(f"Model pre-loading warning: {e}")

# --- 路由 (Routes) ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/simple_sentiment', methods=['POST'])
def simple_sentiment():
    print("API Hit: /api/simple_sentiment", flush=True)
    try:
        data = request.json
        print(f"Received data: {data}", flush=True)
        text = data.get('text', '')
        if not text:
            return jsonify({'error': 'Empty text'}), 400
        
        # --- 規則修正 (Rule-based Override) ---
        # 針對模型容易誤判的強烈情緒字詞進行修正
        # 原因：目前的模型是用「電商評論」訓練的，看到「輸」、「壞」就會覺得是負面。
        # 但人類口語中，「爽」、「水啦」具有絕對的正面權重，應優先於模型判斷。
        # 新增勵志類關鍵字：勇氣、值得、更好、進步
        strong_positive = ['爽', '太棒', '水啦', '舒服', '開心', '贏了', '勇氣', '值得', '更好', '進步', '成長']
        for word in strong_positive:
            if word in text:
                print(f"Rule Hit: Positive keyword '{word}' found.", flush=True)
                return jsonify({
                    'sentiment': "正面 (Positive)",
                    'score': f"1.0000 (關鍵字: {word})",
                    'raw_label': "positive",
                    'explanation': f"因為這句話含有強烈的正面用語「{word}」，所以系統直接判斷為正面。這就像是我們聽到某些關鍵字（如：爽、贏了）就能直接知道對方很開心一樣，不需要再經過複雜的計算。"
                })

        # 針對負面/悲傷情緒的關鍵字修正
        # 補強電商模型對於「心理狀態」判斷的不足
        strong_negative = ['累', '難過', '悲傷', '哀傷', '哭', '回不去', '孤單', '寂寞', '沈默', '沈重', '失望', '痛苦', '憂鬱', '煩', '糟', '屠殺', '死', '殺']
        for word in strong_negative:
            if word in text:
                print(f"Rule Hit: Negative keyword '{word}' found.", flush=True)
                return jsonify({
                    'sentiment': "負面 (Negative)",
                    'score': f"1.0000 (關鍵字: {word})",
                    'raw_label': "negative",
                    'explanation': f"系統檢測到強烈的情緒關鍵字「{word}」。雖然這段文字可能比較含蓄，但這些字眼通常代表著負面或悲傷的心情，因此系統優先將其判定為負面。"
                })

        # 使用真實模型
        classifier = get_sentiment_model()
        # 加入 truncation=True 防止過長文字導致報錯 (BERT 上限通常是 512 tokens)
        # 如果文字太長，模型會自動截斷只看前面的部分
        result = classifier(text, truncation=True, max_length=512)[0]
        
        print(f"DEBUG: Raw model result: {result}", flush=True)
        
        label = result['label']
        score = result['score']
        
        # 處理不同模型的標籤格式 (轉成小寫比對，增加容錯)
        label_lower = str(label).lower()
        
        # 1. 先根據模型原始結果決定 sentiment
        if label_lower in ['positive', 'label_1', 'star 4', 'star 5', 'positive (stars 4 and 5)']:
            final_label = 'positive'
            sentiment = "正面 (Positive)"
        elif label_lower in ['negative', 'label_0', 'star 1', 'star 2', 'star 3', 'negative (stars 1, 2 and 3)']:
            final_label = 'negative'
            sentiment = "負面 (Negative)"
        else:
            print(f"DEBUG: Unrecognized label: {label}", flush=True)
            final_label = 'neutral'
            sentiment = f"中性 (Neutral) - Raw: {label}"

        # 2. 再套用信心門檻機制 (Confidence Threshold)
        # 將門檻從 0.8 降至 0.6，因為文藝/抒情文體的特徵不如電商評論明顯
        threshold = 0.6
        if score < threshold:
             explanation = f"雖然模型初步判斷為{sentiment}，但信心指數 ({score:.4f}) 不夠高（低於 {threshold}），因此系統保守判斷為中性。這通常發生在描述事實、語氣較平淡，或是模型沒看過的文體上。"
             final_label = 'neutral'
             sentiment = "中性 (Neutral)"
        else:
             explanation = f"這是 AI 模型讀完這句話後的判斷。它根據過去學習的大量中文資料，認為這句話有 {score:.2%} 的機率是{sentiment}的。"
        
        return jsonify({
            'sentiment': sentiment,
            'score': f"{score:.4f}",
            'raw_label': final_label,
            'explanation': explanation
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error in simple_sentiment: {e}", flush=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/crawler', methods=['POST'])
def crawler():
    try:
        data = request.json
        keyword = data.get('keyword', '')
        source = data.get('source', 'ptt')
        limit = int(data.get('limit', 10))
        
        if not keyword:
            return jsonify({'error': 'Empty keyword'}), 400
            
        results = []
        if source == 'ptt':
            results = search_ptt(keyword, limit=limit)
        elif source == 'dcard':
            # Dcard 爬蟲需要處理一下回傳格式以符合前端顯示
            dcard_data = search_dcard(keyword, limit=limit)
            for item in dcard_data:
                results.append({
                    'title': item['title'],
                    'link': item['link'],
                    'time': item['time'],
                    'push': f"❤️ {item['like']} | 💬 {item['comment']}"
                })
                
        return jsonify({'results': results})
    except Exception as e:
        print(f"Error in crawler: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/keywords', methods=['POST'])
def keywords():
    try:
        data = request.json
        keyword = data.get('keyword', '')
        limit = 50 # 抓取篇數
        
        if not keyword:
            return jsonify({'error': 'Empty keyword'}), 400
            
        # 抓取資料 (只抓 PTT 做 Demo)
        articles = search_ptt(keyword, limit=limit)
        
        all_words = []
        for article in articles:
            words = jieba.cut(article['title'], cut_all=False)
            for w in words:
                w = w.strip()
                if len(w) > 1 and w not in STOP_WORDS and w != keyword:
                    all_words.append(w)
                    
        word_counts = Counter(all_words)
        top_20 = word_counts.most_common(20)
        
        return jsonify({
            'labels': [x[0] for x in top_20],
            'data': [x[1] for x in top_20]
        })
    except Exception as e:
        print(f"Error in keywords: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/trend', methods=['POST'])
def trend():
    try:
        data = request.json
        keyword = data.get('keyword', '')
        limit = 50
        
        if not keyword:
            return jsonify({'error': 'Empty keyword'}), 400
            
        classifier = get_trend_model()
        articles = search_ptt(keyword, limit=limit)
        
        daily_data = defaultdict(lambda: {'count': 0, 'total_score': 0})
        
        for article in articles:
            title = article['title']
            time_str = article['time']
            
            # 解析時間
            try:
                dt = datetime.strptime(time_str, "%a %b %d %H:%M:%S %Y")
                date_key = dt.strftime("%m/%d")
            except:
                continue
                
            # 情緒評分
            try:
                res = classifier(title[:512])[0]
                stars = int(res['label'].split()[0])
            except:
                stars = 3
                
            daily_data[date_key]['count'] += 1
            daily_data[date_key]['total_score'] += stars
            
        # 整理數據
        processed_data = []
        for date_str, d in daily_data.items():
            processed_data.append({
                'date': date_str,
                'count': d['count'],
                'score': d['total_score'] / d['count']
            })
            
        processed_data.sort(key=lambda x: x['date'])
        
        return jsonify({
            'dates': [x['date'] for x in processed_data],
            'volumes': [x['count'] for x in processed_data],
            'scores': [x['score'] for x in processed_data]
        })
    except Exception as e:
        print(f"Error in trend: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai_analyze', methods=['POST'])
def ai_analyze():
    data = request.json
    text = data.get('text', '')
    api_key = data.get('api_key', '')
    
    if not text or not api_key:
        return jsonify({'error': 'Missing text or API key'}), 400
        
    from openai import OpenAI
    try:
        client = OpenAI(api_key=api_key)
        prompt = f"""
        你是一個高階的語意分析專家。請分析以下留言："{text}"
        請執行以下任務：
        1. 判斷情緒 (Positive, Negative, Neutral)。
        2. 提取關鍵標籤 (Tags)。
        3. 提供一個簡短的摘要。
        請務必只回傳標準的 JSON 格式，格式如下：
        {{
            "sentiment": "情緒",
            "tags": ["標籤1", "標籤2"],
            "summary": "摘要"
        }}
        """
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that outputs JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
        )
        content = response.choices[0].message.content
        # 清理 Markdown
        if content.startswith("```json"): content = content[7:]
        if content.startswith("```"): content = content[3:]
        if content.endswith("```"): content = content[:-3]
        
        return jsonify(json.loads(content.strip()))
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
