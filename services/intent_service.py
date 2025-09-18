"""
Service xử lý các intent đã được phân tích
"""

import logging
from typing import Dict, Any
from datetime import datetime
import requests

logger = logging.getLogger(__name__)

class IntentService:
    def __init__(self):
        self.intent_handlers = {
            "call": self._handle_call,
            "message": self._handle_message,
            "open_app": self._handle_open_app,
            "toggle_feature": self._handle_toggle_feature,
            "get_info": self._handle_get_info,
            "control_media": self._handle_control_media,
            "navigation": self._handle_navigation,
            "search": self._handle_search,
            "reminder": self._handle_reminder,
            "complex_task": self._handle_complex_task,
            "conversation": self._handle_conversation,
            "unknown": self._handle_unknown
        }
        
        # Conversation memory để nhớ ngữ cảnh
        self.conversation_memory = []
        self.user_preferences = {}

    async def process_intent(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Xử lý intent và trả về action result
        """
        intent = intent_result.get("intent", "unknown")
        
        # Lưu vào conversation memory
        self.conversation_memory.append({
            "intent": intent,
            "message": intent_result.get("raw_text", ""),
            "timestamp": datetime.now().isoformat(),
            "entities": intent_result.get("entities", {})
        })
        
        # Giữ chỉ 10 tin nhắn gần nhất
        if len(self.conversation_memory) > 10:
            self.conversation_memory = self.conversation_memory[-10:]
        
        handler = self.intent_handlers.get(intent, self._handle_unknown)
        
        try:
            result = await handler(intent_result)
            
            # Thêm context từ conversation memory nếu cần
            if intent in ["conversation", "complex_task"]:
                result["conversation_context"] = self.conversation_memory[-3:]
            
            return result
        except Exception as e:
            logger.error(f"Lỗi xử lý intent {intent}: {str(e)}")
            return {
                "success": False,
                "action": "error",
                "response_message": f"Có lỗi xảy ra khi xử lý yêu cầu: {str(e)}",
                "requires_device_action": False
            }

    async def _handle_call(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý intent gọi điện"""
        entities = intent_result.get("entities", {})
        contact_name = entities.get("contact_name", "")
        
        if not contact_name:
            return {
                "success": False,
                "action": "call_failed",
                "response_message": "Không thể xác định được tên người cần gọi. Vui lòng nói rõ hơn.",
                "requires_device_action": False
            }
        
        return {
            "success": True,
            "action": "call",
            "response_message": f"Đang gọi cho {contact_name}...",
            "requires_device_action": True,
            "device_command": f"call:{contact_name}",
            "metadata": {"contact_name": contact_name}
        }

    async def _handle_message(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý intent gửi tin nhắn"""
        entities = intent_result.get("entities", {})
        contact_name = entities.get("contact_name", "")
        message_content = entities.get("message_content", "")
        
        if not contact_name:
            return {
                "success": False,
                "action": "message_failed",
                "response_message": "Không thể xác định được người nhận tin nhắn.",
                "requires_device_action": False
            }
        
        if not message_content:
            return {
                "success": False,
                "action": "message_failed", 
                "response_message": "Không có nội dung tin nhắn để gửi.",
                "requires_device_action": False
            }
        
        return {
            "success": True,
            "action": "message",
            "response_message": f"Đang gửi tin nhắn cho {contact_name}: '{message_content}'",
            "requires_device_action": True,
            "device_command": f"message:{contact_name}:{message_content}",
            "metadata": {
                "contact_name": contact_name,
                "message_content": message_content
            }
        }

    async def _handle_open_app(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý intent mở ứng dụng"""
        entities = intent_result.get("entities", {})
        app_name = entities.get("app_name", "")
        
        if not app_name:
            return {
                "success": False,
                "action": "open_app_failed",
                "response_message": "Không thể xác định được ứng dụng cần mở.",
                "requires_device_action": False
            }
        
        # Map tên app thông dụng
        app_mapping = {
            "facebook": "com.facebook.katana",
            "zalo": "com.zing.zalo",
            "messenger": "com.facebook.orca",
            "camera": "com.android.camera2",
            "gallery": "com.android.gallery3d",
            "chrome": "com.android.chrome",
            "youtube": "com.google.android.youtube",
            "gmail": "com.google.android.gm"
        }
        
        app_package = app_mapping.get(app_name.lower(), app_name)
        
        return {
            "success": True,
            "action": "open_app",
            "response_message": f"Đang mở ứng dụng {app_name}...",
            "requires_device_action": True,
            "device_command": f"open_app:{app_package}",
            "metadata": {"app_name": app_name, "package_name": app_package}
        }

    async def _handle_toggle_feature(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý intent bật/tắt tính năng"""
        entities = intent_result.get("entities", {})
        feature_name = entities.get("feature_name", "")
        raw_text = intent_result.get("raw_text", "").lower()
        
        if not feature_name:
            return {
                "success": False,
                "action": "toggle_failed",
                "response_message": "Không thể xác định được tính năng cần bật/tắt.",
                "requires_device_action": False
            }
        
        # Xác định action (bật hay tắt)
        action_type = "on" if any(word in raw_text for word in ["bật", "turn on", "enable"]) else "off"
        action_text = "bật" if action_type == "on" else "tắt"
        
        return {
            "success": True,
            "action": f"toggle_{action_type}",
            "response_message": f"Đang {action_text} {feature_name}...",
            "requires_device_action": True,
            "device_command": f"toggle:{feature_name}:{action_type}",
            "metadata": {"feature_name": feature_name, "action_type": action_type}
        }

    async def _handle_get_info(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý intent lấy thông tin"""
        entities = intent_result.get("entities", {})
        info_type = entities.get("info_type", "general")
        
        if info_type == "time":
            current_time = datetime.now().strftime("%H:%M, %d/%m/%Y")
            return {
                "success": True,
                "action": "get_time",
                "response_message": f"Bây giờ là {current_time}",
                "requires_device_action": False
            }
        
        elif info_type == "date":
            current_date = datetime.now().strftime("%d/%m/%Y")
            weekday = datetime.now().strftime("%A")
            weekday_vn = {
                "Monday": "Thứ Hai",
                "Tuesday": "Thứ Ba", 
                "Wednesday": "Thứ Tư",
                "Thursday": "Thứ Năm",
                "Friday": "Thứ Sáu",
                "Saturday": "Thứ Bảy",
                "Sunday": "Chủ Nhật"
            }.get(weekday, weekday)
            
            return {
                "success": True,
                "action": "get_date",
                "response_message": f"Hôm nay là {weekday_vn}, ngày {current_date}",
                "requires_device_action": False
            }
        
        elif info_type == "weather":
            # Tạm thời trả về thông báo cần cấu hình API thời tiết
            return {
                "success": False,
                "action": "get_weather",
                "response_message": "Tính năng thời tiết đang được phát triển. Cần cấu hình API thời tiết.",
                "requires_device_action": False
            }
        
        else:
            return {
                "success": True,
                "action": "get_info",
                "response_message": "Xin lỗi, tôi chưa hiểu được yêu cầu thông tin này.",
                "requires_device_action": False
            }

    async def _handle_control_media(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý điều khiển media"""
        entities = intent_result.get("entities", {})
        media_action = entities.get("media_action", "")
        raw_text = intent_result.get("raw_text", "").lower()
        
        if "tăng" in raw_text or "volume up" in raw_text:
            return {
                "success": True,
                "action": "volume_up",
                "response_message": "Đang tăng âm lượng...",
                "requires_device_action": True,
                "device_command": "media:volume_up"
            }
        elif "giảm" in raw_text or "volume down" in raw_text:
            return {
                "success": True,
                "action": "volume_down", 
                "response_message": "Đang giảm âm lượng...",
                "requires_device_action": True,
                "device_command": "media:volume_down"
            }
        elif "pause" in raw_text or "dừng" in raw_text:
            return {
                "success": True,
                "action": "media_pause",
                "response_message": "Đang tạm dừng media...",
                "requires_device_action": True,
                "device_command": "media:pause"
            }
        else:
            return {
                "success": False,
                "action": "media_unknown",
                "response_message": "Không hiểu lệnh media. Thử: 'Tăng âm lượng', 'Pause nhạc'",
                "requires_device_action": False
            }

    async def _handle_navigation(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý dẫn đường"""
        entities = intent_result.get("entities", {})
        location = entities.get("location", "")
        raw_text = intent_result.get("raw_text", "")
        
        if not location:
            # Thử extract location từ text
            if "đến" in raw_text:
                location = raw_text.split("đến")[-1].strip()
            elif "to" in raw_text:
                location = raw_text.split("to")[-1].strip()
        
        if location:
            return {
                "success": True,
                "action": "navigation",
                "response_message": f"Đang mở Google Maps để chỉ đường đến {location}...",
                "requires_device_action": True,
                "device_command": f"navigation:{location}"
            }
        else:
            return {
                "success": False,
                "action": "navigation_failed",
                "response_message": "Không thể xác định được địa điểm. VD: 'Chỉ đường đến sân bay'",
                "requires_device_action": False
            }

    async def _handle_search(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý tìm kiếm"""
        entities = intent_result.get("entities", {})
        search_query = entities.get("search_query", "")
        raw_text = intent_result.get("raw_text", "")
        
        if not search_query:
            # Extract search query
            if "tìm" in raw_text:
                search_query = raw_text.split("tìm")[-1].strip()
            elif "search" in raw_text:
                search_query = raw_text.split("search")[-1].strip()
            elif "google" in raw_text:
                search_query = raw_text.replace("google", "").strip()
        
        if search_query:
            return {
                "success": True,
                "action": "search",
                "response_message": f"Đang tìm kiếm '{search_query}' trên Google...",
                "requires_device_action": True,
                "device_command": f"search:{search_query}"
            }
        else:
            return {
                "success": False,
                "action": "search_failed",
                "response_message": "Không thể xác định từ khóa tìm kiếm. VD: 'Tìm kiếm về AI'",
                "requires_device_action": False
            }

    async def _handle_reminder(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý nhắc nhở"""
        entities = intent_result.get("entities", {})
        time_info = entities.get("time", "")
        raw_text = intent_result.get("raw_text", "")
        
        return {
            "success": True,
            "action": "reminder",
            "response_message": f"Đang tạo nhắc nhở: '{raw_text}'",
            "requires_device_action": True,
            "device_command": f"reminder:{raw_text}"
        }

    async def _handle_complex_task(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý tác vụ phức tạp"""
        raw_text = intent_result.get("raw_text", "")
        
        # Phân tích tác vụ phức tạp và chia thành các bước
        steps = []
        if "đặt lịch" in raw_text or "book" in raw_text:
            steps = ["Mở ứng dụng lịch", "Tạo sự kiện mới", "Điền thông tin"]
        elif "mua" in raw_text or "order" in raw_text:
            steps = ["Mở ứng dụng mua sắm", "Tìm kiếm sản phẩm", "Thêm vào giỏ hàng"]
        
        return {
            "success": True,
            "action": "complex_task",
            "response_message": f"Tôi sẽ giúp bạn: {raw_text}. Các bước: {' → '.join(steps)}",
            "requires_device_action": False,
            "metadata": {"steps": steps}
        }

    async def _handle_conversation(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý trò chuyện thông thường"""
        raw_text = intent_result.get("raw_text", "")
        
        # Phản hồi thông minh dựa trên context
        responses = [
            "Tôi hiểu! Bạn có cần tôi giúp điều khiển điện thoại không?",
            "Thú vị! Tôi có thể giúp bạn làm gì với điện thoại?",
            "Được rồi! Bạn muốn thử các tính năng nào của tôi?",
            f"Về '{raw_text}', tôi có thể giúp bạn tìm kiếm thông tin này trên điện thoại."
        ]
        
        import random
        response = random.choice(responses)
        
        return {
            "success": True,
            "action": "conversation",
            "response_message": response,
            "requires_device_action": False
        }

    async def _handle_unknown(self, intent_result: Dict[str, Any]) -> Dict[str, Any]:
        """Xử lý intent không xác định với AI suggestions"""
        raw_text = intent_result.get("raw_text", "")
        
        # AI suggestions dựa trên từ khóa
        suggestions = []
        if any(word in raw_text.lower() for word in ["mở", "open", "khởi động"]):
            suggestions.append("Thử: 'Mở [tên app]' - VD: 'Mở Facebook', 'Mở Camera'")
        if any(word in raw_text.lower() for word in ["gọi", "call", "liên hệ"]):
            suggestions.append("Thử: 'Gọi cho [tên]' - VD: 'Gọi cho mẹ'")
        if any(word in raw_text.lower() for word in ["nhắn", "tin nhắn", "message"]):
            suggestions.append("Thử: 'Nhắn tin cho [tên]: [nội dung]'")
        if any(word in raw_text.lower() for word in ["tìm", "search", "google"]):
            suggestions.append("Thử: 'Tìm kiếm [từ khóa]' - VD: 'Tìm kiếm về AI'")
        
        if not suggestions:
            suggestions = [
                "🎤 Thử nói với voice control",
                "📞 'Gọi cho [tên]'", 
                "📱 'Mở [app]'",
                "🔍 'Tìm kiếm [từ khóa]'",
                "⏰ 'Mấy giờ rồi?'"
            ]
        
        return {
            "success": False,
            "action": "unknown",
            "response_message": f"Tôi chưa hiểu '{raw_text}'. Gợi ý:\n" + "\n".join(suggestions),
            "requires_device_action": False,
            "metadata": {"suggestions": suggestions}
        }
