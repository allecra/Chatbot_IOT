"""
Service tích hợp với Gemini API để phân tích ngôn ngữ tự nhiên
"""

import google.generativeai as genai
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: str):
        self.api_key = api_key
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            logger.warning("Gemini API key không được cung cấp")
            self.model = None

    def is_available(self) -> bool:
        """Kiểm tra xem service có sẵn sàng không"""
        return self.model is not None and bool(self.api_key)

    async def analyze_intent(self, message: str) -> Dict[str, Any]:
        """
        Phân tích intent từ tin nhắn của user
        """
        if not self.is_available():
            return self._fallback_intent_analysis(message)

        try:
            prompt = self._create_intent_prompt(message)
            response = self.model.generate_content(prompt)
            
            # Kiểm tra response
            if not response or not response.text:
                logger.warning("Gemini trả về response rỗng")
                return self._fallback_intent_analysis(message)
            
            # Clean response text
            response_text = response.text.strip()
            logger.info(f"Gemini raw response: {response_text}")
            
            # Tìm JSON trong response
            if '{' in response_text and '}' in response_text:
                start = response_text.find('{')
                end = response_text.rfind('}') + 1
                json_text = response_text[start:end]
                
                try:
                    result = json.loads(json_text)
                    logger.info(f"Gemini parsed successfully: {result}")
                    return result
                except json.JSONDecodeError as e:
                    logger.error(f"JSON parse error: {e}")
                    logger.error(f"JSON text: {json_text}")
            
            # Nếu không parse được JSON, dùng fallback
            logger.warning("Không thể parse JSON từ Gemini, dùng fallback")
            return self._fallback_intent_analysis(message)
            
        except Exception as e:
            logger.error(f"Lỗi phân tích intent với Gemini: {str(e)}")
            return self._fallback_intent_analysis(message)

    def _create_intent_prompt(self, message: str) -> str:
        """Tạo prompt cho Gemini để phân tích intent"""
        return f"""
Bạn là AI Assistant thông minh điều khiển smartphone. Phân tích câu lệnh và trả về JSON:

Câu lệnh: "{message}"

Các intent có thể:
1. "call" - Gọi điện (VD: "Gọi cho mẹ", "Call John", "Liên hệ với bác sĩ")
2. "message" - Gửi tin nhắn (VD: "Nhắn tin cho Lan: Tối nay ăn cơm nhé", "Gửi SMS")
3. "open_app" - Mở ứng dụng (VD: "Mở Facebook", "Launch Camera", "Khởi động Zalo")
4. "toggle_feature" - Bật/tắt tính năng (VD: "Bật wifi", "Turn off bluetooth", "Kích hoạt GPS")
5. "get_info" - Lấy thông tin (VD: "Mấy giờ rồi?", "Thời tiết hôm nay?", "Pin còn bao nhiêu?")
6. "control_media" - Điều khiển media (VD: "Tăng âm lượng", "Pause nhạc", "Next song")
7. "navigation" - Dẫn đường (VD: "Chỉ đường đến Hà Nội", "Tìm quán cà phê gần nhất")
8. "search" - Tìm kiếm (VD: "Tìm trên Google", "Search YouTube", "Tra cứu từ điển")
9. "reminder" - Nhắc nhở (VD: "Nhắc tôi họp lúc 3h", "Set alarm 6am")
10. "complex_task" - Tác vụ phức tạp (VD: "Đặt lịch hẹn với bác sĩ", "Book vé máy bay")
11. "conversation" - Trò chuyện thông thường
12. "unknown" - Không xác định được

Hãy thông minh trong việc hiểu ngữ cảnh và ý định thực sự của người dùng.

Trả về JSON với format:
{{
    "intent": "tên_intent",
    "confidence": 0.95,
    "entities": {{
        "contact_name": "tên người (nếu có)",
        "app_name": "tên app (nếu có)",
        "feature_name": "tên tính năng (nếu có)",
        "message_content": "nội dung tin nhắn (nếu có)",
        "info_type": "loại thông tin cần (nếu có)",
        "media_action": "hành động media (nếu có)",
        "search_query": "từ khóa tìm kiếm (nếu có)",
        "location": "địa điểm (nếu có)",
        "time": "thời gian (nếu có)",
        "additional_params": "các tham số khác (nếu có)"
    }},
    "raw_text": "{message}",
    "suggested_response": "phản hồi gợi ý cho user"
}}

Chỉ trả về JSON, không thêm text khác.
"""

    def _fallback_intent_analysis(self, message: str) -> Dict[str, Any]:
        """
        Phân tích intent đơn giản khi không có Gemini
        """
        message_lower = message.lower()
        
        # Gọi điện
        if any(keyword in message_lower for keyword in ["gọi", "call", "phone"]):
            return {
                "intent": "call",
                "confidence": 0.8,
                "entities": {"contact_name": self._extract_contact_name(message)},
                "raw_text": message
            }
        
        # Gửi tin nhắn
        elif any(keyword in message_lower for keyword in ["nhắn", "tin nhắn", "message", "sms"]):
            return {
                "intent": "message", 
                "confidence": 0.8,
                "entities": {
                    "contact_name": self._extract_contact_name(message),
                    "message_content": self._extract_message_content(message)
                },
                "raw_text": message
            }
        
        # Mở app
        elif any(keyword in message_lower for keyword in ["mở", "open", "launch"]):
            return {
                "intent": "open_app",
                "confidence": 0.8,
                "entities": {"app_name": self._extract_app_name(message)},
                "raw_text": message
            }
        
        # Bật/tắt tính năng
        elif any(keyword in message_lower for keyword in ["bật", "tắt", "turn on", "turn off", "enable", "disable"]):
            return {
                "intent": "toggle_feature",
                "confidence": 0.8,
                "entities": {"feature_name": self._extract_feature_name(message)},
                "raw_text": message
            }
        
        # Tìm kiếm
        elif any(keyword in message_lower for keyword in ["tìm kiếm", "search", "tìm", "google", "youtube", "tra cứu"]):
            return {
                "intent": "search",
                "confidence": 0.8,
                "entities": {"search_query": self._extract_search_query(message)},
                "raw_text": message
            }
        
        # Thông tin
        elif any(keyword in message_lower for keyword in ["mấy giờ", "time", "thời tiết", "weather", "ngày", "date", "giờ"]):
            return {
                "intent": "get_info",
                "confidence": 0.8,
                "entities": {"info_type": self._extract_info_type(message)},
                "raw_text": message
            }
        
        else:
            return {
                "intent": "unknown",
                "confidence": 0.3,
                "entities": {},
                "raw_text": message
            }

    def _extract_contact_name(self, message: str) -> str:
        """Trích xuất tên liên hệ từ tin nhắn"""
        # Logic đơn giản để trích xuất tên
        words = message.split()
        for i, word in enumerate(words):
            if word.lower() in ["cho", "for", "to"] and i + 1 < len(words):
                return words[i + 1].replace(":", "").replace(",", "")
        return ""

    def _extract_message_content(self, message: str) -> str:
        """Trích xuất nội dung tin nhắn"""
        if ":" in message:
            return message.split(":", 1)[1].strip()
        return ""

    def _extract_app_name(self, message: str) -> str:
        """Trích xuất tên ứng dụng"""
        words = message.split()
        for i, word in enumerate(words):
            if word.lower() in ["mở", "open", "launch"] and i + 1 < len(words):
                return words[i + 1]
        return ""

    def _extract_feature_name(self, message: str) -> str:
        """Trích xuất tên tính năng"""
        features = ["wifi", "bluetooth", "gps", "mobile data", "airplane mode"]
        message_lower = message.lower()
        for feature in features:
            if feature in message_lower:
                return feature
        return ""

    def _extract_search_query(self, message: str) -> str:
        """Trích xuất từ khóa tìm kiếm"""
        message_lower = message.lower()
        
        # Loại bỏ các từ khóa trigger
        clean_message = message
        for keyword in ["tìm kiếm", "search", "tìm", "tra cứu", "google", "youtube", "trên"]:
            clean_message = clean_message.replace(keyword, "").strip()
        
        # Loại bỏ dấu ngoặc kép
        clean_message = clean_message.replace('"', '').replace("'", "").strip()
        
        return clean_message if clean_message else "unknown"

    def _extract_info_type(self, message: str) -> str:
        """Trích xuất loại thông tin cần lấy"""
        message_lower = message.lower()
        if any(keyword in message_lower for keyword in ["giờ", "time"]):
            return "time"
        elif any(keyword in message_lower for keyword in ["thời tiết", "weather"]):
            return "weather"
        elif any(keyword in message_lower for keyword in ["ngày", "date"]):
            return "date"
        return "general"
