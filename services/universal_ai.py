"""
Universal AI Assistant - Xử lý mọi yêu cầu tự động
"""

import logging
import json
import re
from typing import Dict, Any, List, Optional
from datetime import datetime
import google.generativeai as genai
from .smart_interpreter import SmartInterpreter

logger = logging.getLogger(__name__)

class UniversalAI:
    def __init__(self, gemini_api_key: str):
        self.api_key = gemini_api_key
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
        
        # Khởi tạo Smart Interpreter
        self.smart_interpreter = SmartInterpreter()
        
        # Knowledge base cho smart responses
        self.knowledge_base = {
            "apps": {
                "nhạc": ["spotify", "youtube music", "zing mp3", "apple music"],
                "video": ["youtube", "netflix", "tiktok"],
                "social": ["facebook", "zalo", "messenger", "instagram"],
                "news": ["vnexpress", "tuoi tre", "thanh nien"],
                "shopping": ["shopee", "lazada", "tiki"],
                "maps": ["google maps", "here maps"],
                "camera": ["camera", "gcam", "open camera"]
            },
            "music_artists": {
                "sơn tùng": "Sơn Tùng M-TP",
                "đen vâu": "Đen Vâu", 
                "erik": "Erik",
                "jack": "Jack",
                "k-icm": "K-ICM"
            },
            "common_tasks": {
                "entertainment": ["mở nhạc", "xem phim", "chơi game"],
                "productivity": ["gửi email", "tạo lịch", "ghi chú"],
                "communication": ["gọi điện", "nhắn tin", "video call"],
                "information": ["thời tiết", "tin tức", "tra cứu"]
            }
        }

    def is_available(self) -> bool:
        return self.model is not None

    async def understand_and_execute(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Hiểu và thực thi yêu cầu một cách thông minh
        """
        try:
            # Bước 0: Smart interpretation trước (luôn hoạt động)
            smart_result = self.smart_interpreter.smart_interpret(user_input)
            logger.info(f"Smart interpretation: {smart_result}")
            
            # Bước 1: Thử deep understanding với AI (nếu có quota)
            if self.is_available():
                try:
                    understanding = await self._deep_understand(user_input, context)
                    # Combine với smart interpretation
                    understanding.update(smart_result)
                except Exception as e:
                    logger.warning(f"AI understanding failed, using smart interpreter: {str(e)}")
                    understanding = self._convert_smart_to_understanding(smart_result)
            else:
                understanding = self._convert_smart_to_understanding(smart_result)
            
            # Bước 2: Lập kế hoạch thực thi từ smart result
            execution_plan = self._create_plan_from_smart_result(smart_result)
            
            # Bước 3: Thực thi từng bước
            results = await self._execute_plan(execution_plan)
            
            return {
                "understanding": understanding,
                "execution_plan": execution_plan,
                "results": results,
                "success": results.get("overall_success", False),
                "mode": "smart_interpreter"
            }
            
        except Exception as e:
            logger.error(f"Lỗi Universal AI: {str(e)}")
            return await self._fallback_processing(user_input)

    def _convert_smart_to_understanding(self, smart_result: Dict[str, Any]) -> Dict[str, Any]:
        """Convert smart interpreter result to understanding format"""
        return {
            "primary_intent": smart_result.get("primary_intent", "general"),
            "emotion": smart_result.get("detected_emotion", "neutral"),
            "confidence": smart_result.get("confidence", 0.8),
            "reasoning": smart_result.get("reasoning", "")
        }

    def _create_plan_from_smart_result(self, smart_result: Dict[str, Any]) -> Dict[str, Any]:
        """Tạo execution plan từ smart interpreter result"""
        action_plan = smart_result.get("action_plan", {})
        action = action_plan.get("action", "")
        
        # CALL ACTIONS
        if action == "call":
            return {
                "steps": [
                    {"action": "call", "target": "phone", "params": {
                        "contact_name": action_plan.get("contact_name", "")
                    }}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        # MESSAGE ACTIONS
        elif action == "message":
            return {
                "steps": [
                    {"action": "message", "target": "sms", "params": {
                        "contact_name": action_plan.get("contact_name", ""),
                        "message_content": action_plan.get("message_content", "")
                    }}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        # DEVICE CONTROL
        elif action == "toggle_feature":
            return {
                "steps": [
                    {"action": "toggle_feature", "target": action_plan.get("target", ""), "params": {
                        "action_type": action_plan.get("action_type", "on")
                    }}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        elif action == "volume_up":
            return {
                "steps": [
                    {"action": "volume_up", "target": "media", "params": {}}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        elif action == "volume_down":
            return {
                "steps": [
                    {"action": "volume_down", "target": "media", "params": {}}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        # INFO REQUESTS
        elif action == "get_info":
            return {
                "steps": [
                    {"action": "get_info", "target": "system", "params": {
                        "info_type": action_plan.get("info_type", "time")
                    }}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        # YOUTUBE SEARCH
        elif action == "youtube_search":
            return {
                "steps": [
                    {"action": "open_app", "target": "youtube", "params": {}},
                    {"action": "search", "target": "youtube", "params": {"query": action_plan.get("search_query", "")}}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        # REGULAR APP OPENING
        elif action == "open_app":
            return {
                "steps": [
                    {"action": "open_app", "target": action_plan.get("target", "chrome"), "params": {}}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        # SEARCH
        elif action == "search":
            return {
                "steps": [
                    {"action": "search", "target": "google", "params": {"query": action_plan.get("search_query", "")}}
                ],
                "reasoning": action_plan.get("reasoning", "")
            }
        
        else:
            # Default fallback
            return {
                "steps": [
                    {"action": "search", "target": "google", "params": {"query": smart_result.get("original_input", "")}}
                ],
                "reasoning": "Smart fallback → Google search"
            }

    async def _deep_understand(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Hiểu sâu yêu cầu của user"""
        
        if not self.is_available():
            return self._rule_based_understanding(user_input)

        try:
            understanding_prompt = f"""
Bạn là Universal AI Assistant siêu thông minh. Phân tích yêu cầu sau:

Yêu cầu: "{user_input}"
Context: {json.dumps(context or {}, ensure_ascii=False)}

Hãy hiểu sâu:
1. Ý định thực sự của user
2. Cảm xúc/tâm trạng
3. Mức độ khẩn cấp
4. Các bước cần thực hiện
5. Thiết bị/ứng dụng cần dùng
6. Thông tin bổ sung cần thiết

Trả về JSON:
{{
    "primary_intent": "mục đích chính",
    "secondary_intents": ["mục đích phụ"],
    "emotion": "happy/neutral/urgent/frustrated",
    "urgency": "low/medium/high",
    "complexity": "simple/medium/complex",
    "required_apps": ["danh sách app cần"],
    "required_actions": ["danh sách hành động"],
    "missing_info": ["thông tin thiếu"],
    "user_goal": "mục tiêu cuối cùng của user",
    "confidence": 0.95
}}
"""
            
            response = self.model.generate_content(understanding_prompt)
            if response and response.text:
                return self._parse_json_response(response.text)
                
        except Exception as e:
            logger.error(f"Lỗi deep understanding: {str(e)}")
        
        return self._rule_based_understanding(user_input)

    def _rule_based_understanding(self, user_input: str) -> Dict[str, Any]:
        """Fallback understanding với rules"""
        user_lower = user_input.lower()
        
        # Phân tích cảm xúc từ từ khóa
        emotion = "neutral"
        if any(word in user_lower for word in ["nhanh", "gấp", "khẩn cấp"]):
            emotion = "urgent"
        elif any(word in user_lower for word in ["vui", "hay", "tuyệt"]):
            emotion = "happy"
        elif any(word in user_lower for word in ["không được", "lỗi", "sao"]):
            emotion = "frustrated"

        # Phân tích độ phức tạp
        complexity = "simple"
        if len(user_input.split()) > 10 or any(word in user_lower for word in ["và", "rồi", "sau đó"]):
            complexity = "complex"
        elif len(user_input.split()) > 5:
            complexity = "medium"

        # Xác định apps cần thiết
        required_apps = []
        for category, apps in self.knowledge_base["apps"].items():
            for app in apps:
                if app in user_lower:
                    required_apps.append(app)

        # Xác định intent chính
        primary_intent = "unknown"
        if any(word in user_lower for word in ["mở", "khởi động", "chạy"]):
            primary_intent = "open_app"
        elif any(word in user_lower for word in ["tìm", "search", "google"]):
            primary_intent = "search"
        elif any(word in user_lower for word in ["gọi", "call"]):
            primary_intent = "call"
        elif any(word in user_lower for word in ["nhạc", "music", "bài hát"]):
            primary_intent = "play_music"

        return {
            "primary_intent": primary_intent,
            "secondary_intents": [],
            "emotion": emotion,
            "urgency": "medium" if emotion == "urgent" else "low",
            "complexity": complexity,
            "required_apps": required_apps,
            "required_actions": [primary_intent] if primary_intent != "unknown" else [],
            "missing_info": [],
            "user_goal": user_input,
            "confidence": 0.7
        }

    async def _create_execution_plan(self, understanding: Dict[str, Any]) -> Dict[str, Any]:
        """Tạo kế hoạch thực thi thông minh"""
        
        primary_intent = understanding.get("primary_intent", "unknown")
        complexity = understanding.get("complexity", "simple")
        required_apps = understanding.get("required_apps", [])
        
        plan = {
            "steps": [],
            "estimated_time": "< 5 giây",
            "requires_user_confirmation": False,
            "fallback_options": []
        }

        # Tạo steps dựa trên intent
        if primary_intent == "play_music":
            artist = self._extract_artist(understanding.get("user_goal", ""))
            if artist:
                plan["steps"] = [
                    {"action": "open_app", "target": "spotify", "params": {"search": artist}},
                    {"action": "search", "target": "music", "params": {"query": artist}},
                    {"action": "play", "target": "media", "params": {"type": "music"}}
                ]
            else:
                plan["steps"] = [
                    {"action": "open_app", "target": "spotify", "params": {}},
                    {"action": "play", "target": "media", "params": {"type": "music"}}
                ]
                
        elif primary_intent == "search":
            search_query = self._extract_search_query(understanding.get("user_goal", ""))
            plan["steps"] = [
                {"action": "open_app", "target": "chrome", "params": {}},
                {"action": "search", "target": "google", "params": {"query": search_query}}
            ]
            
        elif primary_intent == "open_app":
            app_name = self._extract_app_name(understanding.get("user_goal", ""))
            plan["steps"] = [
                {"action": "open_app", "target": app_name, "params": {}}
            ]
            
        else:
            # Complex reasoning cho unknown intents
            plan = await self._smart_reasoning(understanding)

        return plan

    async def _smart_reasoning(self, understanding: Dict[str, Any]) -> Dict[str, Any]:
        """Reasoning thông minh cho các yêu cầu phức tạp"""
        
        user_goal = understanding.get("user_goal", "").lower()
        
        # Entertainment & Fun
        if any(word in user_goal for word in ["chán", "buồn", "vui", "giải trí"]):
            return {
                "steps": [
                    {"action": "open_app", "target": "youtube", "params": {}},
                    {"action": "search", "target": "youtube", "params": {"query": "video hài việt nam"}}
                ],
                "reasoning": "Người dùng cần giải trí → Mở YouTube với video vui"
            }
        
        # Music requests
        elif any(word in user_goal for word in ["nhạc", "music", "bài hát", "nghe"]):
            artist_found = None
            for key, full_name in self.knowledge_base["music_artists"].items():
                if key in user_goal:
                    artist_found = full_name
                    break
            
            if artist_found:
                return {
                    "steps": [
                        {"action": "open_app", "target": "youtube", "params": {}},
                        {"action": "search", "target": "youtube", "params": {"query": f"nhạc {artist_found}"}}
                    ],
                    "reasoning": f"Yêu cầu nghe nhạc {artist_found} → Mở YouTube Music"
                }
            else:
                return {
                    "steps": [
                        {"action": "open_app", "target": "youtube", "params": {}},
                        {"action": "search", "target": "youtube", "params": {"query": "nhạc hay 2024"}}
                    ],
                    "reasoning": "Yêu cầu nghe nhạc → Mở YouTube với nhạc hot"
                }
        
        # Video/Entertainment
        elif any(word in user_goal for word in ["xem", "phim", "video", "clip"]):
            return {
                "steps": [
                    {"action": "open_app", "target": "youtube", "params": {}},
                    {"action": "search", "target": "youtube", "params": {"query": user_goal}}
                ],
                "reasoning": "Yêu cầu xem video → Mở YouTube"
            }
        
        # Shopping
        elif any(word in user_goal for word in ["mua", "shopping", "đặt hàng", "order"]):
            return {
                "steps": [
                    {"action": "open_app", "target": "shopee", "params": {}},
                    {"action": "search", "target": "shopping", "params": {"query": user_goal}}
                ],
                "reasoning": "Yêu cầu mua sắm → Mở Shopee"
            }
        
        # Social/Communication
        elif any(word in user_goal for word in ["nhắn", "gọi", "liên hệ", "chat"]):
            return {
                "steps": [
                    {"action": "open_app", "target": "zalo", "params": {}}
                ],
                "reasoning": "Yêu cầu liên lạc → Mở Zalo"
            }
        
        # Information/Search
        elif any(word in user_goal for word in ["tìm", "search", "tra cứu", "google"]):
            search_query = self._extract_search_query(user_goal)
            return {
                "steps": [
                    {"action": "search", "target": "google", "params": {"query": search_query}}
                ],
                "reasoning": f"Yêu cầu tìm kiếm → Google search '{search_query}'"
            }
        
        # Camera/Photo
        elif any(word in user_goal for word in ["chụp", "ảnh", "camera", "selfie"]):
            return {
                "steps": [
                    {"action": "open_app", "target": "camera", "params": {}}
                ],
                "reasoning": "Yêu cầu chụp ảnh → Mở Camera"
            }
        
        # Games
        elif any(word in user_goal for word in ["chơi", "game", "trò chơi"]):
            return {
                "steps": [
                    {"action": "open_app", "target": "play store", "params": {}},
                    {"action": "search", "target": "play store", "params": {"query": "game hay"}}
                ],
                "reasoning": "Yêu cầu chơi game → Mở Play Store tìm game"
            }
        
        # Default intelligent fallback
        else:
            # Thử đoán intent từ keywords
            if any(word in user_goal for word in ["mở", "open", "khởi động"]):
                app_name = self._smart_extract_app(user_goal)
                return {
                    "steps": [
                        {"action": "open_app", "target": app_name, "params": {}}
                    ],
                    "reasoning": f"Phát hiện yêu cầu mở app → Thử mở {app_name}"
                }
            else:
                return {
                    "steps": [
                        {"action": "search", "target": "google", "params": {"query": user_goal}}
                    ],
                    "reasoning": "Fallback thông minh → Tìm kiếm Google để giải đáp"
                }

    def _smart_extract_app(self, text: str) -> str:
        """Trích xuất app name thông minh"""
        text_lower = text.lower()
        
        # Tìm trong knowledge base
        for category, apps in self.knowledge_base["apps"].items():
            for app in apps:
                if app in text_lower:
                    return app
        
        # Smart guessing
        if any(word in text_lower for word in ["nhạc", "music"]):
            return "spotify"
        elif any(word in text_lower for word in ["video", "clip"]):
            return "youtube"
        elif any(word in text_lower for word in ["ảnh", "photo"]):
            return "camera"
        elif any(word in text_lower for word in ["mua", "shopping"]):
            return "shopee"
        elif any(word in text_lower for word in ["chat", "nhắn"]):
            return "zalo"
        
        return "chrome"  # Default browser

    async def _execute_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Thực thi kế hoạch"""
        
        results = {
            "executed_steps": [],
            "overall_success": True,
            "response_message": "",
            "device_commands": []
        }
        
        for i, step in enumerate(plan.get("steps", [])):
            try:
                step_result = await self._execute_step(step)
                results["executed_steps"].append({
                    "step_number": i + 1,
                    "action": step["action"],
                    "target": step["target"],
                    "success": step_result["success"],
                    "message": step_result["message"]
                })
                
                if step_result.get("device_command"):
                    results["device_commands"].append(step_result["device_command"])
                
                if not step_result["success"]:
                    results["overall_success"] = False
                    
            except Exception as e:
                logger.error(f"Lỗi execute step {i}: {str(e)}")
                results["overall_success"] = False
        
        # Tạo response message
        if results["overall_success"]:
            results["response_message"] = f"✅ Đã thực hiện thành công {len(results['executed_steps'])} bước!"
            if plan.get("reasoning"):
                results["response_message"] += f"\n🧠 Reasoning: {plan['reasoning']}"
        else:
            results["response_message"] = "❌ Một số bước thực thi không thành công"
        
        return results

    async def _execute_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Thực thi một bước"""
        
        action = step["action"]
        target = step["target"]
        params = step.get("params", {})
        
        if action == "open_app":
            app_mapping = {
                "spotify": "com.spotify.music",
                "youtube": "com.google.android.youtube",
                "chrome": "com.android.chrome",
                "shopee": "com.shopee.vn",
                "facebook": "com.facebook.katana",
                "zalo": "com.zing.zalo",
                "camera": "com.android.camera2"
            }
            
            package_name = app_mapping.get(target, target)
            
            return {
                "success": True,
                "message": f"Mở {target}",
                "device_command": f"open_app:{package_name}"
            }
            
        elif action == "search":
            search_query = params.get("query", "")
            
            if target == "google":
                return {
                    "success": True,
                    "message": f"Tìm kiếm '{search_query}' trên Google",
                    "device_command": f"search:{search_query}"
                }
            elif target == "youtube":
                return {
                    "success": True,
                    "message": f"Tìm kiếm '{search_query}' trên YouTube",
                    "device_command": f"youtube_search:{search_query}"
                }
                
        elif action == "play":
            media_type = params.get("type", "music")
            return {
                "success": True,
                "message": f"Phát {media_type}",
                "device_command": f"media:play_{media_type}"
            }
        
        return {"success": False, "message": f"Action {action} chưa được hỗ trợ"}

    def _extract_artist(self, text: str) -> Optional[str]:
        """Trích xuất tên ca sĩ"""
        text_lower = text.lower()
        for key, full_name in self.knowledge_base["music_artists"].items():
            if key in text_lower:
                return full_name
        return None

    def _extract_search_query(self, text: str) -> str:
        """Trích xuất từ khóa tìm kiếm thông minh"""
        # Loại bỏ stop words
        stop_words = ["tìm", "kiếm", "search", "về", "cho", "tôi", "mình", "hãy", "giúp"]
        words = text.split()
        filtered_words = [word for word in words if word.lower() not in stop_words]
        return " ".join(filtered_words) if filtered_words else text

    def _extract_app_name(self, text: str) -> str:
        """Trích xuất tên app thông minh"""
        text_lower = text.lower()
        
        # Tìm trong knowledge base
        for category, apps in self.knowledge_base["apps"].items():
            for app in apps:
                if app in text_lower:
                    return app
        
        # Fallback: tìm từ sau "mở"
        if "mở" in text_lower:
            words = text.split()
            for i, word in enumerate(words):
                if word.lower() == "mở" and i + 1 < len(words):
                    return words[i + 1]
        
        return "unknown"

    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON response an toàn"""
        try:
            if '{' in response_text and '}' in response_text:
                start = response_text.find('{')
                end = response_text.rfind('}') + 1
                json_text = response_text[start:end]
                return json.loads(json_text)
        except:
            pass
        
        return {"error": "Cannot parse JSON", "raw_response": response_text}

    async def _fallback_processing(self, user_input: str) -> Dict[str, Any]:
        """Xử lý fallback khi AI không khả dụng"""
        
        understanding = self._rule_based_understanding(user_input)
        
        # Tạo plan đơn giản
        if understanding["primary_intent"] == "play_music":
            plan = {
                "steps": [{"action": "open_app", "target": "youtube", "params": {}}],
                "reasoning": "Fallback: Mở YouTube để nghe nhạc"
            }
        elif understanding["primary_intent"] == "search":
            query = self._extract_search_query(user_input)
            plan = {
                "steps": [{"action": "search", "target": "google", "params": {"query": query}}],
                "reasoning": "Fallback: Tìm kiếm Google"
            }
        else:
            plan = {
                "steps": [{"action": "search", "target": "google", "params": {"query": user_input}}],
                "reasoning": "Fallback: Tìm kiếm tổng quát"
            }
        
        results = await self._execute_plan(plan)
        
        return {
            "understanding": understanding,
            "execution_plan": plan,
            "results": results,
            "success": results.get("overall_success", False),
            "mode": "fallback"
        }

    def learn_from_interaction(self, user_input: str, result: Dict[str, Any], user_feedback: str = None):
        """Học hỏi từ tương tác"""
        
        learning_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "understanding": result.get("understanding", {}),
            "success": result.get("success", False),
            "user_feedback": user_feedback
        }
        
        # Lưu vào learning database (tạm thời dùng log)
        logger.info(f"Learning record: {learning_record}")
        
        # TODO: Implement proper learning storage and model fine-tuning
