"""
Service điều khiển Android device thông qua ADB
"""

import subprocess
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class AndroidService:
    def __init__(self, adb_path: str = "adb", device_id: Optional[str] = None):
        # Sử dụng đường dẫn ADB cố định
        self.adb_path = r"T:\HK7\he\adb-tools\platform-tools\adb.exe"
        self.device_id = device_id

    def is_connected(self) -> bool:
        """Kiểm tra kết nối với Android device"""
        try:
            result = subprocess.run([self.adb_path, "devices"], 
                                  capture_output=True, text=True, timeout=5)
            return "device" in result.stdout
        except Exception as e:
            logger.error(f"Không thể kiểm tra kết nối ADB: {str(e)}")
            return False

    async def execute_action(self, action_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Thực thi action trên Android device
        """
        if not self.is_connected():
            return {
                "success": False,
                "response_message": "Không thể kết nối với thiết bị Android. Vui lòng kiểm tra ADB.",
                "device_result": "no_connection"
            }

        device_command = action_result.get("device_command", "")
        action = action_result.get("action", "")

        try:
            if action == "call":
                return await self._handle_call_action(device_command)
            elif action == "message":
                return await self._handle_message_action(device_command)
            elif action == "open_app":
                return await self._handle_open_app_action(device_command)
            elif action.startswith("toggle_"):
                return await self._handle_toggle_action(device_command)
            elif action.startswith("volume_") or action == "media_pause":
                return await self._handle_media_action(device_command)
            elif action == "navigation":
                return await self._handle_navigation_action(device_command)
            elif action == "search":
                return await self._handle_search_action(device_command)
            elif action == "reminder":
                return await self._handle_reminder_action(device_command)
            elif action == "universal":
                return await self._handle_universal_action(device_command)
            else:
                return {
                    "success": False,
                    "response_message": f"Action '{action}' chưa được hỗ trợ",
                    "device_result": "unsupported_action"
                }

        except Exception as e:
            logger.error(f"Lỗi thực thi action trên device: {str(e)}")
            return {
                "success": False,
                "response_message": f"Có lỗi xảy ra khi thực thi trên thiết bị: {str(e)}",
                "device_result": "execution_error"
            }

    async def _handle_call_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý gọi điện"""
        # Format: call:contact_name
        parts = device_command.split(":", 1)
        if len(parts) != 2:
            return {"success": False, "response_message": "Lệnh gọi điện không hợp lệ"}

        contact_name = parts[1]
        
        # Tìm số điện thoại từ contact (tạm thời dùng mock)
        phone_number = self._get_contact_phone(contact_name)
        if not phone_number:
            return {
                "success": False,
                "response_message": f"Không tìm thấy số điện thoại của {contact_name}",
                "device_result": "contact_not_found"
            }

        # Thực hiện gọi điện
        cmd = [self.adb_path, "shell", "am", "start", "-a", "android.intent.action.CALL", "-d", f"tel:{phone_number}"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã gọi điện cho {contact_name} ({phone_number})",
                "device_result": "call_initiated"
            }
        else:
            return {
                "success": False,
                "response_message": f"Không thể gọi điện cho {contact_name}",
                "device_result": "call_failed"
            }

    async def _handle_message_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý gửi tin nhắn"""
        # Format: message:contact_name:message_content
        parts = device_command.split(":", 2)
        if len(parts) != 3:
            return {"success": False, "response_message": "Lệnh gửi tin nhắn không hợp lệ"}

        contact_name, message_content = parts[1], parts[2]
        
        # Tìm số điện thoại
        phone_number = self._get_contact_phone(contact_name)
        if not phone_number:
            return {
                "success": False,
                "response_message": f"Không tìm thấy số điện thoại của {contact_name}",
                "device_result": "contact_not_found"
            }

        # Gửi tin nhắn
        cmd = [self.adb_path, "shell", "am", "start", "-a", "android.intent.action.SENDTO", 
               "-d", f"sms:{phone_number}", "--es", "sms_body", message_content]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã mở tin nhắn gửi cho {contact_name}",
                "device_result": "message_app_opened"
            }
        else:
            return {
                "success": False,
                "response_message": f"Không thể mở tin nhắn cho {contact_name}",
                "device_result": "message_failed"
            }

    async def _handle_open_app_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý mở ứng dụng"""
        # Format: open_app:package_name
        parts = device_command.split(":", 1)
        if len(parts) != 2:
            return {"success": False, "response_message": "Lệnh mở app không hợp lệ"}

        app_name = parts[1]
        
        # Map tên app thông dụng mở rộng
        app_mapping = {
            "facebook": "com.facebook.katana",
            "zalo": "com.zing.zalo", 
            "messenger": "com.facebook.orca",
            "camera": "com.android.camera2",
            "máy ảnh": "com.android.camera2",
            "gallery": "com.android.gallery3d",
            "chrome": "com.android.chrome",
            "youtube": "com.google.android.youtube",
            "gmail": "com.google.android.gm",
            "spotify": "com.spotify.music",
            "shopee": "com.shopee.vn",
            "lazada": "com.lazada.android",
            "tiki": "tiki.vn",
            "grab": "com.grabtaxi.passenger",
            "tiktok": "com.zhiliaoapp.musically",
            "instagram": "com.instagram.android",
            "telegram": "org.telegram.messenger",
            "maps": "com.google.android.apps.maps",
            "calculator": "com.android.calculator2",
            "clock": "com.android.deskclock",
            "calendar": "com.android.calendar",
            "settings": "com.android.settings",
            "play store": "com.android.vending",
            # Vietnamese names
            "nhạc": "com.spotify.music",
            "video": "com.google.android.youtube",
            "ảnh": "com.android.camera2",
            "bản đồ": "com.google.android.apps.maps",
            "tin nhắn": "com.zing.zalo",
            "máy tính": "com.android.calculator2",
            "cài đặt": "com.android.settings",
            "danh bạ": "com.android.contacts"
        }
        
        package_name = app_mapping.get(app_name.lower(), app_name)
        
        # Mở ứng dụng
        cmd = [self.adb_path, "shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã mở ứng dụng {app_name}",
                "device_result": "app_opened"
            }
        else:
            # Fallback cho camera
            if app_name.lower() in ["camera", "máy ảnh"]:
                # Thử với intent camera
                cmd_fallback = [self.adb_path, "shell", "am", "start", "-a", "android.media.action.IMAGE_CAPTURE"]
                result_fallback = subprocess.run(cmd_fallback, capture_output=True, text=True)
                
                if result_fallback.returncode == 0:
                    return {
                        "success": True,
                        "response_message": "Đã mở camera",
                        "device_result": "camera_opened_via_intent"
                    }
            
            return {
                "success": False,
                "response_message": f"Không thể mở ứng dụng {app_name}. Thử cài đặt app hoặc kiểm tra tên app.",
                "device_result": "app_open_failed"
            }

    async def _handle_toggle_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý bật/tắt tính năng"""
        # Format: toggle:feature_name:on/off
        parts = device_command.split(":", 2)
        if len(parts) != 3:
            return {"success": False, "response_message": "Lệnh toggle không hợp lệ"}

        feature_name, action_type = parts[1], parts[2]
        
        # Normalize feature name
        feature_name = feature_name.lower().replace("wi-fi", "wifi").replace("-", "")
        
        # Map các tính năng với lệnh ADB
        feature_commands = {
            "wifi": {
                "on": ["shell", "svc", "wifi", "enable"],
                "off": ["shell", "svc", "wifi", "disable"]
            },
            "bluetooth": {
                "on": ["shell", "svc", "bluetooth", "enable"],
                "off": ["shell", "svc", "bluetooth", "disable"]
            },
            "mobile data": {
                "on": ["shell", "svc", "data", "enable"],
                "off": ["shell", "svc", "data", "disable"]
            },
            "mobiledata": {
                "on": ["shell", "svc", "data", "enable"],
                "off": ["shell", "svc", "data", "disable"]
            }
        }
        
        if feature_name not in feature_commands:
            return {
                "success": False,
                "response_message": f"Tính năng '{feature_name}' chưa được hỗ trợ",
                "device_result": "unsupported_feature"
            }

        cmd = [self.adb_path] + feature_commands[feature_name][action_type]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        action_text = "bật" if action_type == "on" else "tắt"
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã {action_text} {feature_name}",
                "device_result": f"feature_toggled_{action_type}"
            }
        else:
            return {
                "success": False,
                "response_message": f"Không thể {action_text} {feature_name}",
                "device_result": "toggle_failed"
            }

    def _get_contact_phone(self, contact_name: str) -> Optional[str]:
        """
        Lấy số điện thoại từ tên contact (mock implementation)
        Trong thực tế, cần truy vấn contact database của Android
        """
        # Mock data cho demo
        mock_contacts = {
            "mẹ": "0369956782",
            "mom": "0369956782",
            "bố": "0334270667", 
            "dad": "0334270667",
            "viet": "0986537005",
            
        }
        
        return mock_contacts.get(contact_name.lower())

    def get_device_info(self) -> Dict[str, Any]:
        """Lấy thông tin thiết bị"""
        if not self.is_connected():
            return {"connected": False}

        try:
            # Lấy model
            model_result = subprocess.run([self.adb_path, "shell", "getprop", "ro.product.model"],
                                        capture_output=True, text=True)
            model = model_result.stdout.strip() if model_result.returncode == 0 else "Unknown"

            # Lấy Android version
            version_result = subprocess.run([self.adb_path, "shell", "getprop", "ro.build.version.release"],
                                          capture_output=True, text=True)
            version = version_result.stdout.strip() if version_result.returncode == 0 else "Unknown"

            return {
                "connected": True,
                "model": model,
                "android_version": version
            }

        except Exception as e:
            logger.error(f"Lỗi lấy thông tin device: {str(e)}")
            return {"connected": False, "error": str(e)}

    def take_screenshot(self) -> bytes:
        """Chụp màn hình điện thoại"""
        if not self.is_connected():
            raise Exception("Device not connected")

        try:
            import tempfile
            import os
            
            # Tạo file temp để lưu screenshot
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                # Chụp screenshot trực tiếp về file temp
                cmd = [self.adb_path, "exec-out", "screencap", "-p"]
                with open(temp_path, 'wb') as f:
                    result = subprocess.run(cmd, stdout=f, check=True)
                
                # Đọc file và trả về bytes
                with open(temp_path, 'rb') as f:
                    screenshot_data = f.read()
                
                return screenshot_data
                
            finally:
                # Xóa file temp
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            
        except Exception as e:
            logger.error(f"Lỗi chụp màn hình: {str(e)}")
            raise Exception(f"Screenshot failed: {str(e)}")

    async def _handle_media_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý điều khiển media"""
        parts = device_command.split(":", 1)
        if len(parts) != 2:
            return {"success": False, "response_message": "Lệnh media không hợp lệ"}

        media_action = parts[1]
        
        if media_action == "volume_up":
            # Tăng âm lượng nhiều lần để rõ ràng
            cmd = [self.adb_path, "shell", "input", "keyevent", "KEYCODE_VOLUME_UP", "KEYCODE_VOLUME_UP", "KEYCODE_VOLUME_UP"]
        elif media_action == "volume_down":
            cmd = [self.adb_path, "shell", "input", "keyevent", "KEYCODE_VOLUME_DOWN", "KEYCODE_VOLUME_DOWN", "KEYCODE_VOLUME_DOWN"]
        elif media_action == "pause":
            cmd = [self.adb_path, "shell", "input", "keyevent", "KEYCODE_MEDIA_PLAY_PAUSE"]
        elif media_action == "mute":
            cmd = [self.adb_path, "shell", "input", "keyevent", "KEYCODE_VOLUME_MUTE"]
        else:
            return {"success": False, "response_message": f"Media action '{media_action}' không được hỗ trợ"}

        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã thực hiện {media_action}",
                "device_result": "media_success"
            }
        else:
            return {
                "success": False,
                "response_message": f"Không thể thực hiện {media_action}",
                "device_result": "media_failed"
            }

    async def _handle_navigation_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý dẫn đường"""
        parts = device_command.split(":", 1)
        if len(parts) != 2:
            return {"success": False, "response_message": "Lệnh navigation không hợp lệ"}

        location = parts[1]
        
        # Mở Google Maps với địa điểm
        import urllib.parse
        encoded_location = urllib.parse.quote(location)
        maps_url = f"https://maps.google.com/maps?q={encoded_location}"
        
        cmd = [self.adb_path, "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", maps_url]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã mở Google Maps chỉ đường đến {location}",
                "device_result": "navigation_success"
            }
        else:
            return {
                "success": False,
                "response_message": f"Không thể mở Maps cho {location}",
                "device_result": "navigation_failed"
            }

    async def _handle_search_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý tìm kiếm"""
        parts = device_command.split(":", 1)
        if len(parts) != 2:
            return {"success": False, "response_message": "Lệnh search không hợp lệ"}

        search_query = parts[1]
        
        # Mở Google Search
        import urllib.parse
        encoded_query = urllib.parse.quote(search_query)
        search_url = f"https://www.google.com/search?q={encoded_query}"
        
        cmd = [self.adb_path, "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", search_url]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã tìm kiếm '{search_query}' trên Google",
                "device_result": "search_success"
            }
        else:
            return {
                "success": False,
                "response_message": f"Không thể tìm kiếm '{search_query}'",
                "device_result": "search_failed"
            }

    async def _handle_reminder_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý nhắc nhở"""
        parts = device_command.split(":", 1)
        if len(parts) != 2:
            return {"success": False, "response_message": "Lệnh reminder không hợp lệ"}

        reminder_text = parts[1]
        
        # Mở Google Assistant hoặc Clock app để tạo reminder
        cmd = [self.adb_path, "shell", "am", "start", "-a", "android.intent.action.SET_ALARM", "--es", "android.intent.extra.alarm.MESSAGE", reminder_text]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "success": True,
                "response_message": f"Đã tạo nhắc nhở: '{reminder_text}'",
                "device_result": "reminder_success"
            }
        else:
            return {
                "success": False,
                "response_message": f"Không thể tạo nhắc nhở",
                "device_result": "reminder_failed"
            }

    async def _handle_universal_action(self, device_command: str) -> Dict[str, Any]:
        """Xử lý universal actions thông minh"""
        
        if device_command.startswith("open_app:"):
            package_name = device_command.split(":", 1)[1]
            return await self._handle_open_app_action(device_command)
            
        elif device_command.startswith("search:"):
            return await self._handle_search_action(device_command)
            
        elif device_command.startswith("youtube_search:"):
            query = device_command.split(":", 1)[1]
            
            # Method 1: Thử mở YouTube app với search intent
            try:
                import urllib.parse
                encoded_query = urllib.parse.quote(query)
                
                # Thử mở YouTube app trước
                cmd1 = [self.adb_path, "shell", "am", "start", "-n", "com.google.android.youtube/.SearchActivity", "-a", "android.intent.action.SEARCH", "--es", "query", query]
                result1 = subprocess.run(cmd1, capture_output=True, text=True)
                
                if result1.returncode == 0:
                    return {
                        "success": True,
                        "response_message": f"Đã mở YouTube app tìm kiếm '{query}'",
                        "device_result": "youtube_app_search_success"
                    }
                
                # Method 2: Fallback - mở YouTube qua browser
                youtube_url = f"https://www.youtube.com/results?search_query={encoded_query}"
                cmd2 = [self.adb_path, "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", youtube_url]
                result2 = subprocess.run(cmd2, capture_output=True, text=True)
                
                if result2.returncode == 0:
                    return {
                        "success": True,
                        "response_message": f"Đã mở YouTube web tìm kiếm '{query}'",
                        "device_result": "youtube_web_search_success"
                    }
                    
            except Exception as e:
                logger.error(f"Lỗi YouTube search: {str(e)}")
            
            return {
                "success": False,
                "response_message": f"Không thể tìm kiếm YouTube cho '{query}'",
                "device_result": "youtube_search_failed"
            }
                
        elif device_command.startswith("media:play_"):
            media_type = device_command.split(":", 1)[1].replace("play_", "")
            
            if media_type == "music":
                # Mở Spotify hoặc YouTube Music
                cmd = [self.adb_path, "shell", "monkey", "-p", "com.spotify.music", "-c", "android.intent.category.LAUNCHER", "1"]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    # Fallback to YouTube Music
                    cmd = [self.adb_path, "shell", "monkey", "-p", "com.google.android.apps.youtube.music", "-c", "android.intent.category.LAUNCHER", "1"]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                
                return {
                    "success": result.returncode == 0,
                    "response_message": "Đã mở ứng dụng nhạc" if result.returncode == 0 else "Không thể mở ứng dụng nhạc",
                    "device_result": "music_app_opened" if result.returncode == 0 else "music_app_failed"
                }
        
        return {
            "success": False,
            "response_message": f"Universal action '{device_command}' chưa được hỗ trợ",
            "device_result": "universal_action_unsupported"
        }
