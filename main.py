"""
Smart Assistant Chatbot - Main Application
Chatbot có khả năng điều khiển smartphone thông qua NLP
"""

import uvicorn
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import logging
from config import config
from services.gemini_service import GeminiService
from services.intent_service import IntentService
from services.android_service import AndroidService
from services.voice_service import VoiceService
from services.prompt_optimizer import PromptOptimizer
from services.universal_ai import UniversalAI
from models.chat_models import ChatRequest, ChatResponse

# Cấu hình logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Khởi tạo FastAPI app
app = FastAPI(
    title="Smart Assistant Chatbot",
    description="Chatbot điều khiển smartphone thông qua NLP",
    version="1.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Khởi tạo services
gemini_service = GeminiService(config.GEMINI_API_KEY)
intent_service = IntentService()
android_service = AndroidService(config.ADB_PATH, config.DEVICE_ID)
voice_service = VoiceService()
prompt_optimizer = PromptOptimizer(config.GEMINI_API_KEY)
universal_ai = UniversalAI(config.GEMINI_API_KEY)

@app.get("/", response_class=HTMLResponse)
async def get_chat_interface():
    """Trả về giao diện chat"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="""
        <html>
            <head><title>Smart Assistant</title></head>
            <body>
                <h1>Smart Assistant Chatbot</h1>
                <p>Giao diện đang được phát triển...</p>
                <p>API endpoint: <code>/chat</code></p>
            </body>
        </html>
        """)

@app.post("/universal-chat", response_model=ChatResponse)
async def universal_chat_endpoint(request: ChatRequest):
    """
    Universal AI endpoint - xử lý mọi yêu cầu tự động
    """
    try:
        logger.info(f"Universal AI nhận: {request.message}")
        
        # Context từ conversation history
        context = {
            "conversation_history": getattr(intent_service, 'conversation_memory', []),
            "user_id": request.user_id,
            "session_id": request.session_id,
            "timestamp": datetime.now().isoformat()
        }
        
        # Universal AI processing
        ai_result = await universal_ai.understand_and_execute(request.message, context)
        
        # Thực thi device commands nếu có
        device_results = []
        execution_plan = ai_result.get("execution_plan", {})
        
        for step in execution_plan.get("steps", []):
            # Convert step to device command based on action type
            action = step["action"]
            target = step["target"]
            params = step.get("params", {})
            
            if action == "call":
                contact_name = params.get("contact_name", "")
                device_command = f"call:{contact_name}"
                device_result = await android_service.execute_action({"device_command": device_command, "action": "call"})
                device_results.append(device_result)
                
            elif action == "message":
                contact_name = params.get("contact_name", "")
                message_content = params.get("message_content", "")
                device_command = f"message:{contact_name}:{message_content}"
                device_result = await android_service.execute_action({"device_command": device_command, "action": "message"})
                device_results.append(device_result)
                
            elif action == "toggle_feature":
                feature_name = target
                action_type = params.get("action_type", "on")
                device_command = f"toggle:{feature_name}:{action_type}"
                device_result = await android_service.execute_action({"device_command": device_command, "action": f"toggle_{action_type}"})
                device_results.append(device_result)
                
            elif action == "volume_up":
                device_command = "media:volume_up"
                device_result = await android_service.execute_action({"device_command": device_command, "action": "volume_up"})
                device_results.append(device_result)
                
            elif action == "volume_down":
                device_command = "media:volume_down"
                device_result = await android_service.execute_action({"device_command": device_command, "action": "volume_down"})
                device_results.append(device_result)
                
            elif action == "get_info":
                info_type = params.get("info_type", "time")
                # Handle info locally, no device action needed
                if info_type == "time":
                    current_time = datetime.now().strftime("%H:%M, %d/%m/%Y")
                    device_results.append({
                        "success": True,
                        "response_message": f"Bây giờ là {current_time}",
                        "device_result": "info_provided"
                    })
                
            elif action == "open_app":
                device_command = f"open_app:{target}"
                device_result = await android_service.execute_action({"device_command": device_command, "action": "open_app"})
                device_results.append(device_result)
                
            elif action == "search" and target == "youtube":
                device_command = f"youtube_search:{params['query']}"
                device_result = await android_service.execute_action({"device_command": device_command, "action": "universal"})
                device_results.append(device_result)
                
            elif action == "search" and target == "google":
                device_command = f"search:{params['query']}"
                device_result = await android_service.execute_action({"device_command": device_command, "action": "search"})
                device_results.append(device_result)
        
        # Tạo response từ device results
        if device_results:
            # Lấy kết quả từ device action thực tế
            last_result = device_results[-1]
            response_message = last_result.get("response_message", "Đã thực thi lệnh")
            overall_success = last_result.get("success", True)
        else:
            response_message = ai_result.get("results", {}).get("response_message", "Đã xử lý yêu cầu")
            overall_success = ai_result.get("success", True)
        
        # Thêm reasoning nếu có
        if ai_result.get("execution_plan", {}).get("reasoning"):
            response_message += f"\n🧠 {ai_result['execution_plan']['reasoning']}"
        
        return ChatResponse(
            message=response_message,
            intent=ai_result.get("understanding", {}).get("primary_intent", "universal"),
            action_taken="universal_ai",
            success=overall_success,
            metadata={
                "ai_understanding": ai_result.get("understanding"),
                "execution_plan": ai_result.get("execution_plan"),
                "device_results": device_results
            }
        )
        
    except Exception as e:
        logger.error(f"Lỗi Universal AI: {str(e)}")
        # Fallback to normal chat
        return await chat_endpoint(request)

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Endpoint chính để xử lý tin nhắn từ user (fallback)
    """
    try:
        logger.info(f"Nhận tin nhắn: {request.message}")
        
        # Bước 0: Tối ưu prompt trước khi phân tích (Meta-AI Layer)
        context = {
            "conversation_history": getattr(intent_service, 'conversation_memory', []),
            "user_id": request.user_id,
            "session_id": request.session_id
        }
        
        optimization_result = await prompt_optimizer.optimize_prompt(request.message, context)
        logger.info(f"Prompt optimization: {optimization_result}")
        
        # Sử dụng prompt đã tối ưu hoặc original
        message_to_analyze = optimization_result.get("optimized_prompt", request.message)
        
        # Bước 1: Phân tích intent bằng Gemini với prompt tối ưu
        intent_result = await gemini_service.analyze_intent(message_to_analyze)
        
        # Boost confidence nếu prompt được tối ưu
        if optimization_result.get("optimization_applied"):
            confidence_boost = optimization_result.get("confidence_boost", 0)
            intent_result["confidence"] = min(1.0, intent_result.get("confidence", 0) + confidence_boost)
            intent_result["optimization_applied"] = True
        
        logger.info(f"Intent phân tích: {intent_result}")
        
        # Bước 2: Xử lý intent
        action_result = await intent_service.process_intent(intent_result)
        logger.info(f"Kết quả xử lý: {action_result}")
        
        # Bước 3: Thực thi hành động trên device (nếu cần)
        if action_result.get("requires_device_action"):
            device_result = await android_service.execute_action(action_result)
            action_result.update(device_result)
        
        # Bước 4: Ghi lại performance để học hỏi
        prompt_optimizer.record_prompt_performance(
            request.message, 
            intent_result, 
            action_result.get("success", False)
        )
        
        # Bước 5: Tạo response với thông tin optimization
        response_message = action_result.get("response_message", "Đã xử lý yêu cầu của bạn.")
        
        # Thêm thông tin optimization nếu có
        if optimization_result.get("optimization_applied"):
            response_message += f"\n💡 Đã tối ưu prompt (confidence +{optimization_result.get('confidence_boost', 0):.1%})"
        
        response = ChatResponse(
            message=response_message,
            intent=intent_result.get("intent", "unknown"),
            action_taken=action_result.get("action", "none"),
            success=action_result.get("success", True),
            metadata={
                "optimization": optimization_result,
                "original_confidence": intent_result.get("confidence", 0),
                "conversation_context": len(getattr(intent_service, 'conversation_memory', []))
            }
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Lỗi xử lý chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "gemini": gemini_service.is_available(),
            "android": android_service.is_connected()
        }
    }

@app.get("/device-info")
async def get_device_info():
    """Lấy thông tin thiết bị Android"""
    try:
        device_info = android_service.get_device_info()
        return device_info
    except Exception as e:
        logger.error(f"Lỗi lấy thông tin device: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi: {str(e)}")

@app.get("/screenshot")
async def get_screenshot():
    """Chụp màn hình điện thoại"""
    try:
        screenshot_data = android_service.take_screenshot()
        
        from fastapi.responses import Response
        return Response(
            content=screenshot_data, 
            media_type="image/png",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"}
        )
    except Exception as e:
        logger.error(f"Lỗi chụp màn hình: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi: {str(e)}")

@app.post("/voice-to-text")
async def voice_to_text(audio: UploadFile = File(...)):
    """Chuyển đổi voice thành text"""
    try:
        if not voice_service.is_available():
            raise HTTPException(status_code=503, detail="Voice service không khả dụng")
        
        # Đọc audio data
        audio_data = await audio.read()
        
        # Chuyển đổi thành text
        text = voice_service.process_audio_upload(audio_data)
        
        if text:
            logger.info(f"Voice to text: {text}")
            return {"text": text, "success": True}
        else:
            return {"text": "", "success": False, "error": "Không thể nhận diện giọng nói"}
            
    except Exception as e:
        logger.error(f"Lỗi voice-to-text: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi: {str(e)}")

@app.get("/ai-insights")
async def get_ai_insights():
    """Lấy insights về AI learning và prompt optimization"""
    try:
        insights = prompt_optimizer.get_learning_insights()
        return insights
    except Exception as e:
        logger.error(f"Lỗi lấy AI insights: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi: {str(e)}")

@app.post("/optimize-prompts")
async def optimize_prompts():
    """Trigger optimization dựa trên recent failures"""
    try:
        insights = prompt_optimizer.get_learning_insights()
        if insights.get("recent_failures"):
            suggestions = await prompt_optimizer.suggest_prompt_improvements(insights["recent_failures"])
            return {
                "suggestions": suggestions,
                "insights": insights
            }
        else:
            return {"message": "Không có failures gần đây để tối ưu"}
    except Exception as e:
        logger.error(f"Lỗi optimize prompts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Lỗi: {str(e)}")

if __name__ == "__main__":
    print("🤖 Khởi động Smart Assistant Chatbot...")
    print(f"📱 Server sẽ chạy tại: http://{config.HOST}:{config.PORT}")
    
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level=config.LOG_LEVEL.lower()
    )
