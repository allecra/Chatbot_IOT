"""
Service xử lý voice input (speech-to-text)
"""

import speech_recognition as sr
import logging
from typing import Optional
import tempfile
import os

logger = logging.getLogger(__name__)

class VoiceService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        try:
            self.microphone = sr.Microphone()
            # Calibrate for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
        except Exception as e:
            logger.warning(f"Không thể khởi tạo microphone: {str(e)}")

    def is_available(self) -> bool:
        """Kiểm tra xem voice service có sẵn sàng không"""
        return self.microphone is not None

    def speech_to_text_from_file(self, audio_file_path: str) -> Optional[str]:
        """Chuyển đổi file audio thành text với translation"""
        try:
            # Convert to WAV if needed
            if not audio_file_path.endswith('.wav'):
                import shutil
                wav_path = audio_file_path.replace(audio_file_path.split('.')[-1], 'wav')
                shutil.copy(audio_file_path, wav_path)
                audio_file_path = wav_path
            
            with sr.AudioFile(audio_file_path) as source:
                # Adjust for noise and energy threshold
                self.recognizer.energy_threshold = 300
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.record(source)
            
            # Multi-language recognition
            languages_to_try = ['vi-VN', 'en-US', 'zh-CN', 'ko-KR', 'ja-JP']
            
            for lang in languages_to_try:
                try:
                    text = self.recognizer.recognize_google(audio, language=lang)
                    logger.info(f"Speech Recognition ({lang}): {text}")
                    
                    # Post-process text
                    processed_text = self._post_process_speech_text(text, lang)
                    return processed_text
                    
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as e:
                    logger.error(f"Google Speech API error for {lang}: {e}")
                    continue
            
            logger.warning("Không thể nhận diện giọng nói với bất kỳ ngôn ngữ nào")
            return None
            
        except Exception as e:
            logger.error(f"Lỗi speech-to-text: {str(e)}")
            return None

    def listen_from_microphone(self, timeout: int = 5) -> Optional[str]:
        """Nghe từ microphone và chuyển thành text"""
        if not self.is_available():
            return None
            
        try:
            with self.microphone as source:
                logger.info("Đang nghe...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            # Thử với Google Speech Recognition
            try:
                text = self.recognizer.recognize_google(audio, language='vi-VN')
                logger.info(f"Đã nhận diện: {text}")
                return text
            except sr.UnknownValueError:
                logger.warning("Không thể nhận diện giọng nói")
                return None
            except sr.RequestError as e:
                logger.error(f"Lỗi Google Speech API: {e}")
                # Fallback to offline
                try:
                    text = self.recognizer.recognize_sphinx(audio)
                    return text
                except:
                    return None
                    
        except sr.WaitTimeoutError:
            logger.warning("Timeout - không nghe thấy âm thanh")
            return None
        except Exception as e:
            logger.error(f"Lỗi nghe microphone: {str(e)}")
            return None

    def process_audio_upload(self, audio_data: bytes) -> Optional[str]:
        """Xử lý file audio được upload"""
        try:
            # Lưu audio data vào file tạm
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_file.write(audio_data)
                temp_path = temp_file.name
            
            try:
                # Convert to text
                text = self.speech_to_text_from_file(temp_path)
                return text
            finally:
                # Xóa file tạm
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
        except Exception as e:
            logger.error(f"Lỗi xử lý audio upload: {str(e)}")
            return None

    def _post_process_speech_text(self, text: str, language: str) -> str:
        """Xử lý text sau khi nhận diện giọng nói"""
        
        # Normalize text
        text = text.strip()
        
        # Language-specific corrections
        if language == 'vi-VN':
            # Vietnamese corrections
            corrections = {
                "wifi": "wifi",
                "wi-fi": "wifi", 
                "bluetooth": "bluetooth",
                "blue tooth": "bluetooth",
                "camera": "camera",
                "máy ảnh": "camera",
                "âm lượng": "âm lượng",
                "volume": "âm lượng",
                "gọi điện": "gọi điện",
                "nhắn tin": "nhắn tin"
            }
            
            text_lower = text.lower()
            for wrong, correct in corrections.items():
                if wrong in text_lower:
                    text = text.replace(wrong, correct)
        
        elif language == 'en-US':
            # English to Vietnamese translation for common commands
            translations = {
                "turn on wifi": "bật wifi",
                "turn off wifi": "tắt wifi", 
                "turn on bluetooth": "bật bluetooth",
                "turn off bluetooth": "tắt bluetooth",
                "open camera": "mở camera",
                "volume up": "tăng âm lượng",
                "volume down": "giảm âm lượng",
                "call mom": "gọi điện cho mẹ",
                "call dad": "gọi điện cho bố"
            }
            
            text_lower = text.lower()
            for en, vi in translations.items():
                if en in text_lower:
                    text = vi
                    break
        
        return text
