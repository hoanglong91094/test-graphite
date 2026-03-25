import os
from google import genai
from google.genai import types

from agent_vic import phan_tich_co_phieu 

# NHỚ DÁN LẠI API KEY CỦA BẠN VÀO ĐÂY NHÉ
os.environ["GEMINI_API_KEY"] = "AIzaSyArIh4PK4cl54KQun7vCXt7y3TheY5AdHw"

client = genai.Client()

cau_hoi = """
Này trợ lý AI, tôi đang có một khoản tiền nhàn rỗi. 
Hãy dùng công cụ của bạn để phân tích giúp tôi 2 mã cổ phiếu là VIC và FPT. 
Dựa vào dữ liệu 30 ngày qua, hãy cho tôi lời khuyên xem có nên đầu tư vào mã nào lúc này không nhé.
"""

print("🧠 Agent đang suy nghĩ và lên kế hoạch...")

# SỰ KHÁC BIỆT NẰM Ở ĐÂY: Dùng client.chats để tạo Vòng lặp Agent
chat = client.chats.create(
    model='gemini-2.5-flash',
    config=types.GenerateContentConfig(
        tools=[phan_tich_co_phieu], 
        temperature=0.2, # Hạ nhiệt độ xuống thấp để AI bớt "sáng tạo" lung tung và tập trung vào số liệu
    )
)

response = chat.send_message(cau_hoi)

print("\n=== BÁO CÁO TỪ AGENT CỦA BẠN ===")
print(response.text)