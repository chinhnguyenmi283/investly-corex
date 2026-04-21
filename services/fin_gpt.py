import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv() # Tự động tải các biến môi trường từ file .env

# --- Cấu hình ---
# QUAN TRỌNG: Lấy API Key của bạn từ Google AI Studio: https://aistudio.google.com/app/apikey
# và thiết lập nó như một biến môi trường.
# Ví dụ trên Linux/macOS: export GOOGLE_API_KEY="YOUR_API_KEY"
# Hoặc bạn có thể điền trực tiếp vào đây (không khuyến khích cho production):
# os.environ['GOOGLE_API_KEY'] = "YOUR_API_KEY"

# --- Tải mô hình ---
llm = None
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
    # Chọn model. Khuyên dùng 'gemini-1.5-flash' hoặc 'gemini-1.5-pro'
    llm = genai.GenerativeModel('gemini-3.1-flash-lite-preview')
    print("Đã cấu hình và tải mô hình Gemini thành công.")
except Exception as e:
    print(f"Lỗi khi cấu hình Gemini: {e}")
    print("Vui lòng đảm bảo bạn đã đặt biến môi trường GOOGLE_API_KEY.")

# --- Hàm Chat ---
def generate_response(prompt: str, chat_history: list) -> str:
    """
    Tạo phản hồi từ Gemini API dựa trên prompt và lịch sử chat.
    """
    if not llm:
        return "Lỗi: Mô hình Gemini chưa được cấu hình. Vui lòng kiểm tra lại GOOGLE_API_KEY."

    # Gemini API sử dụng một định dạng lịch sử khác
    gemini_history = []
    system_instruction = "You are a helpful financial assistant for the Vietnamese stock market. Be concise and clear."
    
    for msg in chat_history:
        if msg['role'] == 'system':
            system_instruction = msg['content']
            continue
        role = 'model' if msg['role'] == 'assistant' else 'user'
        gemini_history.append({'role': role, 'parts': [msg['content']]})

    # Cấu hình lại model với system instruction
    model_with_system_prompt = genai.GenerativeModel(
        'gemini-1.5-flash',
        system_instruction=system_instruction
    )

    try:
        # Bắt đầu phiên chat với lịch sử đã có
        chat_session = model_with_system_prompt.start_chat(history=gemini_history)
        response = chat_session.send_message(prompt)
        assistant_message = response.text
        
        # Cập nhật lại chat_history gốc của ứng dụng
        chat_history.append({"role": "user", "content": prompt})
        chat_history.append({"role": "assistant", "content": assistant_message})
        
        return assistant_message
    except Exception as e:
        print(f"Lỗi trong quá trình tạo phản hồi: {e}")
        return f"Đã xảy ra lỗi khi tạo câu trả lời: {e}"

def generate_text(prompt: str) -> str:
    """
    Tạo văn bản từ một prompt duy nhất sử dụng Gemini.
    Hàm này phù hợp cho các tác vụ không cần duy trì lịch sử trò chuyện.
    """
    if not llm:
        return "Lỗi: Mô hình Gemini chưa được cấu hình."

    try:
        response = llm.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Lỗi khi tạo văn bản: {e}")
        return f"Lỗi: {e}"