"""
Smart Command Interpreter - Hiểu mọi loại yêu cầu
"""

import re
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class SmartInterpreter:
    def __init__(self):
        # Mở rộng knowledge base
        self.smart_patterns = {
            # Entertainment patterns
            "entertainment": {
                "keywords": ["chán", "buồn", "vui", "giải trí", "fun", "boring"],
                "actions": [
                    {"app": "youtube", "search": "video hài việt nam"},
                    {"app": "tiktok", "search": ""},
                    {"app": "spotify", "search": "nhạc vui"}
                ],
                "response": "Tôi hiểu bạn cần giải trí! Hãy thử"
            },
            
            # Music patterns  
            "music": {
                "keywords": ["nhạc", "music", "bài hát", "nghe", "phát"],
                "artists": {
                    "sơn tùng": "Sơn Tùng M-TP",
                    "đen vâu": "Đen Vâu",
                    "erik": "Erik", 
                    "jack": "Jack",
                    "k-icm": "K-ICM",
                    "bích phương": "Bích Phương",
                    "hòa minzy": "Hòa Minzy"
                },
                "default_action": {"app": "youtube", "search": "nhạc hay 2024"}
            },
            
            # Shopping patterns
            "shopping": {
                "keywords": ["mua", "shopping", "đặt hàng", "order", "cần"],
                "categories": {
                    "điện thoại": "smartphone",
                    "laptop": "laptop", 
                    "quần áo": "fashion",
                    "đồ ăn": "food",
                    "quà": "gift",
                    "sách": "books"
                },
                "apps": ["shopee", "lazada", "tiki"]
            },
            
            # Information patterns
            "information": {
                "keywords": ["tìm", "search", "tra cứu", "google", "thông tin"],
                "types": {
                    "tin tức": "news",
                    "thời tiết": "weather", 
                    "giá": "price",
                    "địa chỉ": "location",
                    "hướng dẫn": "tutorial"
                }
            }
        }

    def smart_interpret(self, user_input: str) -> Dict[str, Any]:
        """Hiểu thông minh yêu cầu của user"""
        
        user_lower = user_input.lower()
        
        # Phân tích cảm xúc
        emotion = self._detect_emotion(user_input)
        
        # Phân tích intent chính
        primary_intent = self._detect_primary_intent(user_input)
        
        # Tạo action plan
        action_plan = self._create_smart_action_plan(user_input, primary_intent, emotion)
        
        return {
            "original_input": user_input,
            "detected_emotion": emotion,
            "primary_intent": primary_intent,
            "action_plan": action_plan,
            "confidence": action_plan.get("confidence", 0.8),
            "reasoning": action_plan.get("reasoning", "")
        }

    def _detect_emotion(self, text: str) -> str:
        """Phát hiện cảm xúc"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["chán", "buồn", "boring", "sad"]):
            return "bored"
        elif any(word in text_lower for word in ["vui", "happy", "excited", "haha"]):
            return "happy"
        elif any(word in text_lower for word in ["gấp", "nhanh", "urgent", "khẩn cấp"]):
            return "urgent"
        elif any(word in text_lower for word in ["không", "lỗi", "sao", "tại sao"]):
            return "frustrated"
        else:
            return "neutral"

    def _detect_primary_intent(self, text: str) -> str:
        """Phát hiện intent chính với độ ưu tiên đúng"""
        text_lower = text.lower()
        
        # PRIORITY 1: Communication (cao nhất vì là tác vụ quan trọng)
        if any(word in text_lower for word in ["gọi", "call", "liên hệ", "phone", "điện thoại", "điện"]):
            return "call"
        elif any(word in text_lower for word in ["nhắn", "tin nhắn", "message", "sms", "gửi tin"]):
            return "message"
        
        # PRIORITY 2: Device Control
        elif any(word in text_lower for word in ["bật", "tắt", "turn on", "turn off", "enable", "disable"]):
            return "toggle_feature"
        elif any(word in text_lower for word in ["tăng", "giảm", "volume", "âm lượng"]):
            return "control_media"
        
        # PRIORITY 3: Information
        elif any(word in text_lower for word in ["mấy giờ", "time", "thời gian", "ngày", "date"]):
            return "get_info"
        
        # PRIORITY 4: Entertainment & Apps
        elif any(word in text_lower for word in self.smart_patterns["entertainment"]["keywords"]):
            return "entertainment"
        elif any(word in text_lower for word in self.smart_patterns["music"]["keywords"]):
            return "music"
        elif any(word in text_lower for word in self.smart_patterns["shopping"]["keywords"]):
            return "shopping"
        elif any(word in text_lower for word in self.smart_patterns["information"]["keywords"]):
            return "information"
        elif any(word in text_lower for word in ["mở", "open", "khởi động", "chạy"]):
            return "open_app"
        
        else:
            return "general"

    def _create_smart_action_plan(self, text: str, intent: str, emotion: str) -> Dict[str, Any]:
        """Tạo action plan thông minh"""
        
        text_lower = text.lower()
        
        # CALL INTENT (cả call và communication)  
        if intent == "call" or intent == "communication":
            # Kiểm tra xem có phải gọi điện không
            if any(word in text_lower for word in ["gọi", "call", "điện"]):
                contact_name = self._extract_contact_name(text)
                return {
                    "action": "call",
                    "target": "phone",
                    "contact_name": contact_name,
                    "reasoning": f"Yêu cầu gọi điện cho {contact_name} → Thực hiện cuộc gọi",
                    "confidence": 0.95
                }
            # Nếu không phải gọi điện thì là nhắn tin
            else:
                contact_name = self._extract_contact_name(text)
                message_content = self._extract_message_content(text)
                return {
                    "action": "message",
                    "target": "sms",
                    "contact_name": contact_name,
                    "message_content": message_content,
                    "reasoning": f"Yêu cầu nhắn tin cho {contact_name} → Mở tin nhắn",
                    "confidence": 0.95
                }
        
        # MESSAGE INTENT  
        elif intent == "message":
            contact_name = self._extract_contact_name(text)
            message_content = self._extract_message_content(text)
            return {
                "action": "message",
                "target": "sms",
                "contact_name": contact_name,
                "message_content": message_content,
                "reasoning": f"Yêu cầu nhắn tin cho {contact_name} → Mở tin nhắn",
                "confidence": 0.95
            }
        
        # DEVICE CONTROL
        elif intent == "toggle_feature":
            feature = self._extract_feature_name(text)
            action_type = "on" if any(word in text_lower for word in ["bật", "turn on", "enable"]) else "off"
            action_text = "bật" if action_type == "on" else "tắt"
            return {
                "action": "toggle_feature",
                "target": feature,
                "action_type": action_type,
                "reasoning": f"Yêu cầu {action_text} {feature} → Điều khiển thiết bị",
                "confidence": 0.9
            }
        
        elif intent == "control_media":
            if "tăng" in text_lower or "volume up" in text_lower:
                return {
                    "action": "volume_up",
                    "target": "media",
                    "reasoning": "Yêu cầu tăng âm lượng → Điều khiển volume",
                    "confidence": 0.95
                }
            elif "giảm" in text_lower or "volume down" in text_lower:
                return {
                    "action": "volume_down", 
                    "target": "media",
                    "reasoning": "Yêu cầu giảm âm lượng → Điều khiển volume",
                    "confidence": 0.95
                }
        
        # TIME/INFO
        elif intent == "get_info":
            return {
                "action": "get_info",
                "target": "system",
                "info_type": "time",
                "reasoning": "Yêu cầu thông tin thời gian → Trả về thời gian hiện tại",
                "confidence": 0.9
            }
        
        elif intent == "entertainment":
            if emotion == "bored":
                return {
                    "action": "youtube_search",
                    "target": "youtube",
                    "search_query": "video hài việt nam",
                    "reasoning": "Phát hiện user chán → Mở YouTube với video vui để giải trí",
                    "confidence": 0.9
                }
        
        elif intent == "music":
            # Tìm ca sĩ
            artist_found = None
            for artist_key, artist_name in self.smart_patterns["music"]["artists"].items():
                if artist_key in text_lower:
                    artist_found = artist_name
                    break
            
            if artist_found:
                return {
                    "action": "youtube_search",
                    "target": "youtube",
                    "search_query": f"nhạc {artist_found}",
                    "reasoning": f"Yêu cầu nghe nhạc {artist_found} → YouTube search",
                    "confidence": 0.95
                }
            else:
                return {
                    "action": "youtube_search", 
                    "target": "youtube",
                    "search_query": "nhạc hay 2024",
                    "reasoning": "Yêu cầu nghe nhạc → YouTube với nhạc hot",
                    "confidence": 0.8
                }
        
        elif intent == "shopping":
            # Tìm category
            category_found = None
            for cat_key, cat_name in self.smart_patterns["shopping"]["categories"].items():
                if cat_key in text_lower:
                    category_found = cat_name
                    break
            
            search_query = category_found if category_found else text
            
            return {
                "action": "open_app",
                "target": "shopee",
                "search_query": search_query,
                "reasoning": f"Yêu cầu mua sắm → Mở Shopee tìm '{search_query}'",
                "confidence": 0.85
            }
        
        elif intent == "information":
            search_query = self._extract_search_query(text)
            return {
                "action": "search",
                "target": "google", 
                "search_query": search_query,
                "reasoning": f"Yêu cầu thông tin → Google search '{search_query}'",
                "confidence": 0.9
            }
        
        elif intent == "open_app":
            app_name = self._smart_extract_app(text)
            
            # Nếu có từ khóa search thì làm search
            if any(word in text_lower for word in ["video", "hài", "clip", "phim"]):
                search_query = self._extract_search_query(text)
                return {
                    "action": "youtube_search",
                    "target": "youtube",
                    "search_query": search_query,
                    "reasoning": f"Yêu cầu mở {app_name} với nội dung '{search_query}'",
                    "confidence": 0.9
                }
            else:
                return {
                    "action": "open_app",
                    "target": app_name,
                    "reasoning": f"Yêu cầu mở app → Mở {app_name}",
                    "confidence": 0.8
                }
        
        else:
            # General fallback - Kiểm tra lại có phải call/message không
            if any(word in text_lower for word in ["gọi", "call", "điện"]):
                contact_name = self._extract_contact_name(text)
                return {
                    "action": "call",
                    "target": "phone",
                    "contact_name": contact_name,
                    "reasoning": f"Fallback detect: Gọi điện cho {contact_name}",
                    "confidence": 0.8
                }
            elif any(word in text_lower for word in ["nhắn", "message", "tin"]):
                contact_name = self._extract_contact_name(text)
                return {
                    "action": "message",
                    "target": "sms", 
                    "contact_name": contact_name,
                    "reasoning": f"Fallback detect: Nhắn tin cho {contact_name}",
                    "confidence": 0.8
                }
            else:
                return {
                    "action": "search",
                    "target": "google",
                    "search_query": text,
                    "reasoning": "Fallback thông minh → Tìm kiếm Google",
                    "confidence": 0.6
                }

    def _extract_search_query(self, text: str) -> str:
        """Trích xuất search query thông minh"""
        # Remove common words
        stop_words = ["tìm", "kiếm", "search", "về", "cho", "tôi", "mình", "hãy", "giúp", "mở", "gì", "đó"]
        words = text.split()
        filtered_words = [word for word in words if word.lower() not in stop_words]
        return " ".join(filtered_words) if filtered_words else text

    def _smart_extract_app(self, text: str) -> str:
        """Extract app name với AI logic"""
        text_lower = text.lower()
        
        # Direct app names
        app_names = ["facebook", "zalo", "youtube", "camera", "spotify", "shopee", "instagram", "tiktok"]
        for app in app_names:
            if app in text_lower:
                return app
        
        # Vietnamese app names
        vn_apps = {
            "nhạc": "spotify",
            "video": "youtube", 
            "ảnh": "camera",
            "tin nhắn": "zalo",
            "mua sắm": "shopee",
            "bản đồ": "maps"
        }
        
        for vn_name, app in vn_apps.items():
            if vn_name in text_lower:
                return app
        
        # Context-based guessing
        if any(word in text_lower for word in ["vui", "hài", "funny"]):
            return "youtube"
        elif any(word in text_lower for word in ["liên lạc", "chat"]):
            return "zalo"
        
        return "chrome"  # Default

    def _extract_contact_name(self, text: str) -> str:
        """Trích xuất tên liên hệ"""
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in ["cho", "for", "to", "với"] and i + 1 < len(words):
                return words[i + 1].replace(":", "").replace(",", "")
        return ""

    def _extract_message_content(self, text: str) -> str:
        """Trích xuất nội dung tin nhắn"""
        if ":" in text:
            return text.split(":", 1)[1].strip()
        return ""

    def _extract_feature_name(self, text: str) -> str:
        """Trích xuất tên tính năng"""
        features = ["wifi", "bluetooth", "gps", "mobile data", "airplane mode"]
        text_lower = text.lower()
        for feature in features:
            if feature in text_lower:
                return feature
        return ""
