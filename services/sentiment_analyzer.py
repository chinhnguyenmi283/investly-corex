import os
import json
from typing import Literal
from services.fin_gpt import llm, generate_text # import the loaded model and new text generation function

Sentiment = Literal["Tích cực", "Tiêu cực", "Trung tính", "Lỗi"]

def analyze_sentiment_and_summarize(text: str) -> dict:
    """
    Phân tích cảm xúc và tóm tắt một đoạn văn bản sử dụng Gemini.
    """
    if not llm:
        return {"sentiment": "Lỗi", "summary": "Mô hình Gemini chưa được cấu hình."}

    # Rút gọn văn bản nếu quá dài để tiết kiệm token
    text_to_analyze = text[:2000] 

    prompt = f"""
Bạn là một chuyên gia phân tích tài chính. Hãy đọc và phân tích bình luận sau đây về thị trường chứng khoán Việt Nam.

Bình luận:
---
{text_to_analyze}
---

Dựa vào bình luận trên, hãy thực hiện hai yêu cầu sau và trả lời dưới dạng một đối tượng JSON duy nhất:
1.  **sentiment**: Phân tích cảm xúc chung của bình luận. Chỉ sử dụng một trong ba giá trị: "Tích cực", "Tiêu cực", hoặc "Trung tính".
2.  **summary**: Tóm tắt ngắn gọn ý chính của bình luận trong một câu (khoảng 15-25 từ).

Ví dụ định dạng JSON đầu ra:
{{
  "sentiment": "Tích cực",
  "summary": "Nhà đầu tư kỳ vọng cổ phiếu ngành ngân hàng sẽ tăng trưởng mạnh nhờ lợi nhuận quý 1 khả quan."
}}

JSON của bạn:"""

    try:
        response_text = generate_text(prompt)
        # Model có thể trả về JSON nằm trong cặp ```json ... ```
        clean_response = response_text.strip().replace('```json', '').replace('```', '').strip()
        result = json.loads(clean_response)
        
        # Chuẩn hóa giá trị sentiment
        sentiment = result.get("sentiment", "Trung tính").capitalize()
        if "tích cực" in sentiment.lower():
            sentiment = "Tích cực"
        elif "tiêu cực" in sentiment.lower():
            sentiment = "Tiêu cực"
        else:
            sentiment = "Trung tính"

        return {
            "sentiment": sentiment,
            "summary": result.get("summary", "Không có tóm tắt.")
        }

    except (json.JSONDecodeError, AttributeError, Exception) as e:
        print(f"Lỗi khi phân tích và tóm tắt: {e}")
        # print(f"Response text from model: {response_text}") # Uncomment for debugging
        return {"sentiment": "Lỗi", "summary": "Không thể phân tích phản hồi từ AI."}

def analyze_discussions_sentiment(file_path: str) -> dict:
    """
    Đọc file markdown, phân tích cảm xúc và tóm tắt các thảo luận.
    """
    if not os.path.exists(file_path):
        return {"error": f"File không tìm thấy tại: {file_path}"}

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    comments = content.split('---\n\n')
    
    analysis_results = []
    # Giới hạn số lượng bình luận để phân tích, tránh tốn nhiều API call
    comments_to_process = [c for c in comments if c.strip() and not c.strip().startswith("#")][:15]

    for comment in comments_to_process:
        try:
            actual_comment = comment.split(':\n', 1)[1]
            # Chỉ phân tích các bình luận có độ dài hợp lý
            if len(actual_comment.strip()) > 50: 
                 result = analyze_sentiment_and_summarize(actual_comment)
                 if result["sentiment"] != "Lỗi":
                    analysis_results.append(result)
        except IndexError:
            continue

    if not analysis_results:
        return {"overall_sentiment": "Không có đủ dữ liệu", "total_comments_analyzed": 0, "details": {}, "summaries": {}}

    sentiments = [res["sentiment"] for res in analysis_results]
    sentiment_counts = {
        "Tích cực": sentiments.count("Tích cực"),
        "Tiêu cực": sentiments.count("Tiêu cực"),
        "Trung tính": sentiments.count("Trung tính")
    }

    overall_sentiment = max(sentiment_counts, key=sentiment_counts.get) if any(sentiment_counts.values()) else "Không xác định"
    
    # Nhóm các tóm tắt theo cảm xúc
    summaries = {
        "Tích cực": [res["summary"] for res in analysis_results if res["sentiment"] == "Tích cực"],
        "Tiêu cực": [res["summary"] for res in analysis_results if res["sentiment"] == "Tiêu cực"],
        "Trung tính": [res["summary"] for res in analysis_results if res["sentiment"] == "Trung tính"],
    }

    return {
        "overall_sentiment": overall_sentiment,
        "total_comments_analyzed": len(analysis_results),
        "details": sentiment_counts,
        "summaries": summaries
    }