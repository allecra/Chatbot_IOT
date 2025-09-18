# 📡 API Documentation - Smart Assistant Chatbot

## 🌐 **Base URL**
```
http://localhost:3000
```

## 🔐 **Authentication**
- **API Key**: Required for Gemini API (configured in `.env`)
- **Device Authorization**: ADB connection requires USB debugging
- **CORS**: Enabled for all origins in development

## 📋 **API Endpoints**

### **1. Chat & AI Endpoints**

#### **POST /universal-chat**
Universal AI endpoint cho mọi loại yêu cầu.

**Request:**
```json
{
  "message": "Bật wifi",
  "user_id": "user123",
  "session_id": "session456"
}
```

**Response:**
```json
{
  "message": "Đã bật wifi\n🧠 Yêu cầu bật wifi → Điều khiển thiết bị",
  "intent": "toggle_feature",
  "action_taken": "universal_ai",
  "success": true,
  "metadata": {
    "ai_understanding": {
      "primary_intent": "toggle_feature",
      "emotion": "neutral",
      "confidence": 0.9
    },
    "execution_plan": {
      "steps": [
        {
          "action": "toggle_feature",
          "target": "wifi",
          "params": {"action_type": "on"}
        }
      ],
      "reasoning": "Yêu cầu bật wifi → Điều khiển thiết bị"
    },
    "device_results": [
      {
        "success": true,
        "response_message": "Đã bật wifi",
        "device_result": "feature_toggled_on"
      }
    ]
  }
}
```

#### **POST /chat**
Fallback chat endpoint với basic processing.

**Request:** Same as `/universal-chat`

**Response:** Simplified response format

#### **POST /voice-to-text**
Chuyển đổi audio thành text với multi-language support.

**Request:**
```http
Content-Type: multipart/form-data
audio: [WAV file blob]
```

**Response:**
```json
{
  "text": "Bật wifi",
  "success": true,
  "language_detected": "vi-VN",
  "confidence": 0.95
}
```

### **2. Monitoring Endpoints**

#### **GET /health**
System health check.

**Response:**
```json
{
  "status": "healthy",
  "services": {
    "gemini": true,
    "android": true,
    "voice": true
  },
  "uptime": "2h 30m",
  "version": "1.0.0"
}
```

#### **GET /ai-insights**
AI learning và performance insights.

**Response:**
```json
{
  "status": "available",
  "total_interactions": 150,
  "success_rate": 94.5,
  "average_confidence": 0.87,
  "intent_performance": {
    "call": {"total": 25, "success": 24},
    "toggle_feature": {"total": 40, "success": 38},
    "open_app": {"total": 35, "success": 33}
  },
  "top_success_patterns": [
    {"pattern": "bật [FEATURE]", "success_rate": 98},
    {"pattern": "mở [APP]", "success_rate": 95}
  ]
}
```

#### **GET /device-info**
Thông tin thiết bị Android được kết nối.

**Response:**
```json
{
  "connected": true,
  "model": "Xiaomi Redmi Note 12",
  "android_version": "13",
  "api_level": 33,
  "screen_resolution": "1080x2400",
  "battery_level": 85,
  "wifi_status": "connected",
  "bluetooth_status": "enabled"
}
```

### **3. Device Control Endpoints**

#### **GET /screenshot**
Chụp màn hình thiết bị real-time.

**Response:**
```http
Content-Type: image/png
Cache-Control: no-cache, no-store, must-revalidate

[PNG image data]
```

**Usage:**
```html
<img src="/screenshot?t=1234567890" alt="Phone Screen">
```

#### **POST /optimize-prompts**
Trigger AI optimization dựa trên recent failures.

**Response:**
```json
{
  "suggestions": [
    "Sử dụng tên app chính xác hơn",
    "Thêm context về thiết bị cụ thể",
    "Rõ ràng hơn về hành động mong muốn"
  ],
  "insights": {
    "recent_failures": 3,
    "improvement_potential": "15%"
  }
}
```

## 🎯 **Intent Types & Parameters**

### **Communication Intents**

#### **Call Intent**
```json
{
  "intent": "call",
  "entities": {
    "contact_name": "mẹ"
  },
  "device_command": "call:mẹ"
}
```

#### **Message Intent**
```json
{
  "intent": "message",
  "entities": {
    "contact_name": "Lan",
    "message_content": "Hello"
  },
  "device_command": "message:Lan:Hello"
}
```

### **Device Control Intents**

#### **Toggle Feature**
```json
{
  "intent": "toggle_feature",
  "entities": {
    "feature_name": "wifi",
    "action_type": "on"
  },
  "device_command": "toggle:wifi:on"
}
```

#### **Media Control**
```json
{
  "intent": "control_media",
  "entities": {
    "media_action": "volume_up"
  },
  "device_command": "media:volume_up"
}
```

### **App Control Intents**

#### **Open App**
```json
{
  "intent": "open_app",
  "entities": {
    "app_name": "facebook",
    "package_name": "com.facebook.katana"
  },
  "device_command": "open_app:com.facebook.katana"
}
```

#### **Search**
```json
{
  "intent": "search",
  "entities": {
    "search_query": "video hài",
    "platform": "youtube"
  },
  "device_command": "youtube_search:video hài"
}
```

## 🔄 **Webhook Integration**

### **Webhook Events**
```json
POST /webhook/events
{
  "event_type": "command_executed",
  "timestamp": "2024-09-18T10:30:00Z",
  "data": {
    "user_input": "Bật wifi",
    "intent": "toggle_feature",
    "success": true,
    "execution_time": 0.5
  }
}
```

### **Supported Events**
- `command_executed` - Khi lệnh được thực thi
- `device_connected` - Khi thiết bị kết nối
- `device_disconnected` - Khi thiết bị ngắt kết nối
- `error_occurred` - Khi có lỗi xảy ra
- `ai_learning_update` - Khi AI học được pattern mới

## 📊 **Rate Limiting**

### **API Limits**
```yaml
Endpoints:
  /universal-chat: 100 requests/minute
  /chat: 200 requests/minute
  /voice-to-text: 50 requests/minute
  /screenshot: 30 requests/minute
  /health: No limit

Gemini API:
  Free Tier: 50 requests/day
  Paid Tier: Based on plan
```

### **Error Responses**
```json
{
  "error": "rate_limit_exceeded",
  "message": "Too many requests",
  "retry_after": 60,
  "current_usage": "45/50"
}
```

## 🔧 **SDK & Client Libraries**

### **Python Client**
```python
from smart_assistant_client import SmartAssistant

client = SmartAssistant("http://localhost:3000")

# Send command
response = client.send_command("Bật wifi")
print(f"Success: {response.success}")
print(f"Message: {response.message}")

# Voice command
audio_file = "command.wav"
response = client.voice_command(audio_file)
```

### **JavaScript Client**
```javascript
class SmartAssistantClient {
  constructor(baseUrl = 'http://localhost:3000') {
    this.baseUrl = baseUrl;
  }
  
  async sendCommand(message) {
    const response = await fetch(`${this.baseUrl}/universal-chat`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message})
    });
    return await response.json();
  }
  
  async voiceCommand(audioBlob) {
    const formData = new FormData();
    formData.append('audio', audioBlob);
    
    const response = await fetch(`${this.baseUrl}/voice-to-text`, {
      method: 'POST',
      body: formData
    });
    return await response.json();
  }
}

// Usage
const client = new SmartAssistantClient();
const result = await client.sendCommand('Bật wifi');
```

## 🔍 **Error Handling**

### **Error Response Format**
```json
{
  "error": {
    "code": "DEVICE_NOT_CONNECTED",
    "message": "Android device not connected",
    "details": "Please check USB connection and ADB authorization",
    "timestamp": "2024-09-18T10:30:00Z",
    "request_id": "req_123456"
  },
  "suggestions": [
    "Check USB cable connection",
    "Restart ADB server",
    "Re-authorize device"
  ]
}
```

### **Error Codes**
| Code | Description | Solution |
|------|-------------|----------|
| `DEVICE_NOT_CONNECTED` | Android device not found | Check ADB connection |
| `GEMINI_QUOTA_EXCEEDED` | AI API quota exceeded | Wait or upgrade plan |
| `VOICE_RECOGNITION_FAILED` | Speech not recognized | Speak clearer or use text |
| `APP_NOT_FOUND` | App package not installed | Install app or check name |
| `PERMISSION_DENIED` | Device permission missing | Grant permissions on device |
| `COMMAND_TIMEOUT` | Command execution timeout | Check device responsiveness |

## 📈 **Analytics & Metrics**

### **Usage Analytics**
```json
GET /analytics/usage
{
  "daily_commands": 245,
  "top_intents": [
    {"intent": "open_app", "count": 89},
    {"intent": "toggle_feature", "count": 67},
    {"intent": "search", "count": 45}
  ],
  "success_rate": 94.3,
  "avg_response_time": 0.52,
  "voice_usage_percentage": 35.7
}
```

### **Performance Metrics**
```json
GET /analytics/performance
{
  "response_times": {
    "p50": 0.3,
    "p95": 0.8,
    "p99": 1.2
  },
  "error_rates": {
    "4xx": 2.1,
    "5xx": 0.8
  },
  "throughput": {
    "requests_per_second": 15.3,
    "peak_rps": 45.2
  }
}
```

## 🔧 **Development API**

### **Debug Endpoints**
```bash
# Development only
GET /debug/logs          # Recent log entries
GET /debug/config        # Current configuration
GET /debug/memory        # Memory usage stats
POST /debug/reload       # Reload services
```

### **Testing Endpoints**
```bash
# Testing utilities
POST /test/mock-device   # Mock device responses
POST /test/simulate      # Simulate commands
GET /test/coverage       # Test coverage stats
```

---

## 📞 **Support**

For API support and questions:
- **📧 Email**: api-support@smartassistant.dev
- **📖 Documentation**: [GitHub Wiki](https://github.com/yourusername/smart-assistant-chatbot/wiki)
- **🐛 Issues**: [GitHub Issues](https://github.com/yourusername/smart-assistant-chatbot/issues)

---

**API Version: 1.0.0 | Last Updated: 2024-09-18**
