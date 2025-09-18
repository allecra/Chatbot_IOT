"""
Prompt Optimizer Service - Tự động tối ưu và tạo lại prompt
"""

import logging
import json
from typing import Dict, Any, List
from datetime import datetime
import google.generativeai as genai

logger = logging.getLogger(__name__)

class PromptOptimizer:
    def __init__(self, gemini_api_key: str):
        self.api_key = gemini_api_key
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
            self.meta_model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.meta_model = None
        
        # Lưu trữ prompt performance
        self.prompt_history = []
        self.success_patterns = []
        self.failure_patterns = []

    def is_available(self) -> bool:
        return self.meta_model is not None

    async def optimize_prompt(self, original_message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Tự động tối ưu prompt trước khi gửi đến Gemini chính
        """
        if not self.is_available():
            return {"optimized_prompt": original_message, "optimization_applied": False}

        try:
            # Phân tích message và context
            analysis_prompt = self._create_analysis_prompt(original_message, context)
            analysis_response = self.meta_model.generate_content(analysis_prompt)
            
            if analysis_response and analysis_response.text:
                analysis_result = self._parse_analysis(analysis_response.text)
                
                # Tạo prompt tối ưu
                optimized_prompt = self._generate_optimized_prompt(
                    original_message, 
                    analysis_result,
                    context
                )
                
                return {
                    "original_message": original_message,
                    "optimized_prompt": optimized_prompt,
                    "optimization_applied": True,
                    "analysis": analysis_result,
                    "confidence_boost": analysis_result.get("confidence_boost", 0)
                }
            
        except Exception as e:
            logger.error(f"Lỗi tối ưu prompt: {str(e)}")
        
        return {"optimized_prompt": original_message, "optimization_applied": False}

    def _create_analysis_prompt(self, message: str, context: Dict[str, Any] = None) -> str:
        """Tạo prompt để phân tích message"""
        context_info = ""
        if context and context.get("conversation_history"):
            recent_history = context["conversation_history"][-3:]
            context_info = f"\nNgữ cảnh hội thoại gần đây:\n{json.dumps(recent_history, ensure_ascii=False)}"

        return f"""
Bạn là Meta-AI Prompt Optimizer. Phân tích tin nhắn sau và đưa ra đánh giá:

Tin nhắn gốc: "{message}"
{context_info}

Hãy phân tích:
1. Ý định thực sự của user (intent)
2. Độ rõ ràng của câu lệnh (1-10)
3. Thiếu thông tin gì?
4. Có thể hiểu sai không?
5. Cách diễn đạt tốt hơn

Trả về JSON:
{{
    "intent_analysis": "phân tích ý định",
    "clarity_score": 8,
    "missing_info": ["thông tin thiếu"],
    "ambiguity_risk": "low/medium/high",
    "improved_phrasing": "cách diễn đạt tốt hơn",
    "confidence_boost": 0.2,
    "optimization_needed": true/false
}}
"""

    def _parse_analysis(self, analysis_text: str) -> Dict[str, Any]:
        """Parse kết quả phân tích"""
        try:
            if '{' in analysis_text and '}' in analysis_text:
                start = analysis_text.find('{')
                end = analysis_text.rfind('}') + 1
                json_text = analysis_text[start:end]
                return json.loads(json_text)
        except:
            pass
        
        # Fallback analysis
        return {
            "intent_analysis": "Không thể phân tích",
            "clarity_score": 5,
            "missing_info": [],
            "ambiguity_risk": "medium",
            "improved_phrasing": analysis_text,
            "confidence_boost": 0,
            "optimization_needed": False
        }

    def _generate_optimized_prompt(self, message: str, analysis: Dict[str, Any], context: Dict[str, Any] = None) -> str:
        """Tạo prompt được tối ưu"""
        
        if not analysis.get("optimization_needed", False):
            return message
        
        # Thêm context nếu cần
        context_enhancement = ""
        if analysis.get("missing_info"):
            context_enhancement = f"\nLưu ý: Có thể thiếu thông tin về {', '.join(analysis['missing_info'])}"
        
        # Thêm clarification nếu ambiguous
        clarification = ""
        if analysis.get("ambiguity_risk") == "high":
            clarification = f"\nCâu lệnh có thể hiểu theo nhiều cách. Ý định có thể là: {analysis.get('intent_analysis', '')}"
        
        # Sử dụng improved phrasing nếu có
        improved_message = analysis.get("improved_phrasing", message)
        
        optimized_prompt = f"""
Phân tích câu lệnh được tối ưu:

Câu lệnh gốc: "{message}"
Câu lệnh cải tiến: "{improved_message}"
Độ rõ ràng: {analysis.get('clarity_score', 5)}/10
{context_enhancement}
{clarification}

Hãy phân tích với độ chính xác cao nhất.
"""
        
        return optimized_prompt.strip()

    def record_prompt_performance(self, message: str, intent_result: Dict[str, Any], success: bool):
        """Ghi lại hiệu suất prompt để học hỏi"""
        record = {
            "timestamp": datetime.now().isoformat(),
            "message": message,
            "intent": intent_result.get("intent"),
            "confidence": intent_result.get("confidence", 0),
            "success": success,
            "entities_found": len(intent_result.get("entities", {}))
        }
        
        self.prompt_history.append(record)
        
        # Phân loại patterns
        if success and intent_result.get("confidence", 0) > 0.8:
            self.success_patterns.append({
                "message_pattern": self._extract_pattern(message),
                "intent": intent_result.get("intent"),
                "confidence": intent_result.get("confidence")
            })
        elif not success or intent_result.get("confidence", 0) < 0.5:
            self.failure_patterns.append({
                "message_pattern": self._extract_pattern(message),
                "intent": intent_result.get("intent", "unknown"),
                "confidence": intent_result.get("confidence", 0)
            })
        
        # Giữ chỉ 100 records gần nhất
        if len(self.prompt_history) > 100:
            self.prompt_history = self.prompt_history[-100:]
        if len(self.success_patterns) > 50:
            self.success_patterns = self.success_patterns[-50:]
        if len(self.failure_patterns) > 50:
            self.failure_patterns = self.failure_patterns[-50:]

    def _extract_pattern(self, message: str) -> str:
        """Trích xuất pattern từ message"""
        # Đơn giản hóa message thành pattern
        words = message.lower().split()
        
        # Thay thế tên riêng bằng placeholder
        pattern_words = []
        for word in words:
            if word in ["mẹ", "bố", "mom", "dad"] or word.istitle():
                pattern_words.append("[CONTACT]")
            elif word in ["facebook", "zalo", "camera", "chrome", "youtube", "gmail"]:
                pattern_words.append("[APP]")
            elif word.isdigit():
                pattern_words.append("[NUMBER]")
            else:
                pattern_words.append(word)
        
        return " ".join(pattern_words)

    def get_learning_insights(self) -> Dict[str, Any]:
        """Lấy insights từ learning data"""
        if len(self.prompt_history) < 10:
            return {"status": "insufficient_data"}
        
        # Tính toán metrics
        total_requests = len(self.prompt_history)
        successful_requests = sum(1 for r in self.prompt_history if r["success"])
        success_rate = successful_requests / total_requests
        
        avg_confidence = sum(r["confidence"] for r in self.prompt_history) / total_requests
        
        # Top successful patterns
        intent_success = {}
        for record in self.prompt_history:
            intent = record["intent"]
            if intent not in intent_success:
                intent_success[intent] = {"total": 0, "success": 0}
            intent_success[intent]["total"] += 1
            if record["success"]:
                intent_success[intent]["success"] += 1
        
        return {
            "status": "available",
            "total_interactions": total_requests,
            "success_rate": round(success_rate * 100, 2),
            "average_confidence": round(avg_confidence, 3),
            "intent_performance": intent_success,
            "top_success_patterns": self.success_patterns[-5:],
            "recent_failures": self.failure_patterns[-3:]
        }

    async def suggest_prompt_improvements(self, recent_failures: List[Dict[str, Any]]) -> List[str]:
        """Đề xuất cải tiến prompt dựa trên failures"""
        if not self.is_available() or not recent_failures:
            return []

        try:
            failures_text = "\n".join([f"- {f['message_pattern']} (confidence: {f['confidence']})" for f in recent_failures])
            
            improvement_prompt = f"""
Phân tích các prompt thất bại sau và đề xuất cải tiến:

Các pattern thất bại:
{failures_text}

Đề xuất 3-5 cách cải tiến prompt để tăng độ chính xác:
1. Cách diễn đạt rõ ràng hơn
2. Thêm context cần thiết
3. Tránh ambiguity
4. Optimize cho intent classification
5. Cải thiện entity extraction

Chỉ trả về list các đề xuất, mỗi dòng một đề xuất.
"""
            
            response = self.meta_model.generate_content(improvement_prompt)
            if response and response.text:
                suggestions = [line.strip() for line in response.text.split('\n') if line.strip() and not line.strip().isdigit()]
                return suggestions[:5]  # Lấy tối đa 5 suggestions
                
        except Exception as e:
            logger.error(f"Lỗi tạo suggestions: {str(e)}")
        
        return []
