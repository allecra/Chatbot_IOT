# 📋 Smart Assistant Chatbot - Technical Documentation

## 🏗️ **Kiến trúc tổng thể (Architecture)**

### **Kiến trúc Microservices**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API   │    │   AI Services   │
│   (Web UI)      │◄──►│   (FastAPI)     │◄──►│   (Gemini AI)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │  Intent Engine  │              │
         │              │  (NLP Parser)   │              │
         │              └─────────────────┘              │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Voice Input   │    │ Android Service │    │   Device APIs   │
│ (Speech-to-Text)│    │   (ADB Bridge)  │    │  (Screenshots)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ Android Device  │
                       │   (Physical)    │
                       └─────────────────┘
```

## 🔧 **Công nghệ được sử dụng**

### **Backend Technologies:**
- **FastAPI** (Python 3.8+) - Web framework hiện đại, async/await
- **Uvicorn** - ASGI server cho production
- **Pydantic** - Data validation và serialization
- **Python-dotenv** - Environment configuration management

### **AI & NLP Technologies:**
- **Google Gemini API** (gemini-1.5-flash) - Large Language Model
- **Speech Recognition** - Speech-to-text processing
- **PyAudio** - Audio input/output handling
- **Natural Language Processing** - Intent classification & entity extraction

### **Android Integration:**
- **Android Debug Bridge (ADB)** - Device communication protocol
- **Scrcpy** - Screen mirroring và remote control
- **Android Intents** - System-level action execution

### **Frontend Technologies:**
- **HTML5** - Modern web standards
- **CSS3** - Advanced styling với gradients, animations
- **Vanilla JavaScript** - No framework dependencies
- **WebRTC** - Real-time audio recording
- **Fetch API** - Modern HTTP client

## 🧠 **Thuật toán được áp dụng**

### **1. Natural Language Understanding (NLU) Pipeline:**

```python
Input Text → Preprocessing → Intent Classification → Entity Extraction → Action Planning
```

**Chi tiết:**
- **Preprocessing**: Text normalization, encoding handling
- **Intent Classification**: 12 loại intent với confidence scoring
- **Entity Extraction**: Named Entity Recognition cho contacts, apps, features
- **Action Planning**: Multi-step task decomposition

### **2. Intent Classification Algorithm:**

```python
def classify_intent(message):
    # Step 1: Gemini AI Analysis
    gemini_result = gemini_api.analyze(message)
    
    if gemini_result.confidence > 0.7:
        return gemini_result
    
    # Step 2: Fallback Rule-based Classification
    return rule_based_classifier(message)
```

**12 Intent Categories:**
1. `call` - Phone calls
2. `message` - SMS/messaging
3. `open_app` - Application launching
4. `toggle_feature` - System settings
5. `get_info` - Information queries
6. `control_media` - Media control
7. `navigation` - GPS/Maps
8. `search` - Web search
9. `reminder` - Alarms/reminders
10. `complex_task` - Multi-step operations
11. `conversation` - Natural chat
12. `unknown` - Fallback category

### **3. Conversation Memory Algorithm:**

```python
class ConversationMemory:
    def __init__(self, max_history=10):
        self.memory = []
        self.max_history = max_history
    
    def add_interaction(self, intent, entities, response):
        self.memory.append({
            "timestamp": datetime.now(),
            "intent": intent,
            "entities": entities,
            "response": response
        })
        
        # Keep only recent interactions
        if len(self.memory) > self.max_history:
            self.memory = self.memory[-self.max_history:]
    
    def get_context(self, n=3):
        return self.memory[-n:]
```

## 🔄 **Flow của Chat System**

### **1. User Input Flow:**
```
User Input (Text/Voice) 
    ↓
[Voice] → Speech-to-Text → Text
    ↓
Text Preprocessing
    ↓
Gemini AI Analysis
    ↓
Intent Classification + Entity Extraction
    ↓
Intent Service Processing
    ↓
[If Device Action] → Android Service → ADB Commands → Device
    ↓
Response Generation
    ↓
Frontend Display
```

### **2. Voice Control Flow:**
```
User clicks 🎤
    ↓
Browser requests microphone permission
    ↓
MediaRecorder starts recording (max 10s)
    ↓
Audio data captured as WAV blob
    ↓
POST /voice-to-text endpoint
    ↓
SpeechRecognition processes audio
    ↓
Text result returned to frontend
    ↓
Auto-populate input field
    ↓
Execute normal chat flow
```

### **3. Android Control Flow:**
```
Chat Intent → Action Result
    ↓
Android Service receives device_command
    ↓
Command parsing & validation
    ↓
ADB command construction
    ↓
Execute via subprocess
    ↓
Result parsing & response
    ↓
Status update to frontend
```

## 📚 **Thư viện và Dependencies**

### **Core Dependencies:**
```python
fastapi==0.104.1           # Modern web framework
uvicorn==0.24.0            # ASGI server
google-generativeai==0.3.2 # Gemini AI integration
pydantic==2.5.0            # Data validation
python-multipart==0.0.6    # File upload support
websockets==12.0           # Real-time communication
requests==2.31.0           # HTTP client
python-dotenv==1.0.0       # Environment management
aiofiles==23.2.0           # Async file operations
speechrecognition==3.10.0  # Speech-to-text
pyaudio==0.2.11           # Audio input/output
```

### **System Tools:**
- **Android SDK Platform Tools** - ADB commands
- **Scrcpy** - Screen mirroring
- **Windows PowerShell** - System integration

## 🏢 **Nền tảng được hỗ trợ**

### **Operating Systems:**
- ✅ **Windows 10/11** (Primary)
- ⚠️ **macOS** (Partial - cần cài ADB)
- ⚠️ **Linux** (Partial - cần cài ADB)

### **Mobile Platforms:**
- ✅ **Android 5.0+** (Primary support)
- 🔄 **iOS** (Planned - via Shortcuts)

### **Browsers:**
- ✅ **Chrome/Edge** (Full support)
- ✅ **Firefox** (Full support)
- ⚠️ **Safari** (Limited voice support)

### **Android Devices:**
- ✅ **Physical devices** (USB debugging)
- ✅ **Android emulators** (BlueStacks, AVD)
- ✅ **Android TV/Auto** (Experimental)

## 🔀 **Data Flow Architecture**

### **Request Processing Pipeline:**
```
HTTP Request → FastAPI Router → Pydantic Validation → Service Layer → Business Logic → ADB Execution → Response
```

### **Real-time Features:**
```
Frontend Timer (1s) → Screenshot API → ADB screencap → Image processing → HTTP Response → Frontend Display
```

### **Voice Processing:**
```
Microphone → MediaRecorder → WAV Blob → FormData → FastAPI Upload → SpeechRecognition → Text → NLP Pipeline
```

## 🧮 **Algorithms & AI Models**

### **1. Gemini AI Integration:**
- **Model**: `gemini-1.5-flash`
- **Temperature**: 0.7 (balanced creativity/accuracy)
- **Max tokens**: 1024
- **Language**: Multilingual (Vietnamese + English)

### **2. Intent Classification:**
- **Hybrid approach**: AI + Rule-based fallback
- **Confidence threshold**: 0.7
- **Entity extraction**: Regex + AI parsing
- **Context awareness**: Last 10 interactions

### **3. Speech Recognition:**
- **Primary**: Google Speech API (cloud)
- **Fallback**: CMU Sphinx (offline)
- **Languages**: Vietnamese, English
- **Audio format**: WAV, 16kHz, mono

## 📊 **Performance Metrics**

### **Response Times:**
- **Text chat**: ~500ms average
- **Voice processing**: ~2-3s
- **Screenshot update**: ~1s
- **ADB commands**: ~200-500ms

### **Resource Usage:**
- **Memory**: ~50-100MB
- **CPU**: 5-15% during active use
- **Network**: Minimal (only AI API calls)
- **Storage**: ~500MB (including tools)

## 🔐 **Security & Privacy**

### **API Security:**
- Environment variables cho sensitive data
- CORS configuration
- Input validation với Pydantic
- Error handling và logging

### **Device Security:**
- ADB connection requires user authorization
- Local network only (no external device access)
- No persistent storage of personal data
- Voice data processed locally when possible

## 🚀 **Scalability & Extensions**

### **Planned Features:**
- **IoT Integration** - Smart home control
- **Multi-device support** - Control multiple phones
- **Cloud deployment** - Remote access
- **AI training** - Custom model fine-tuning
- **Plugin system** - Custom command extensions

### **Architecture Benefits:**
- **Modular design** - Easy to extend
- **Service separation** - Independent scaling
- **API-first** - Integration friendly
- **Event-driven** - Real-time capabilities

## 📈 **Development Roadmap**

### **Phase 1** (Completed):
- ✅ Basic NLP understanding
- ✅ Android device control
- ✅ Web interface
- ✅ Voice control
- ✅ Real-time screen mirroring

### **Phase 2** (In Progress):
- 🔄 Advanced AI conversations
- 🔄 Context awareness
- 🔄 Multi-language support
- 🔄 Performance optimization

### **Phase 3** (Planned):
- 📋 iOS support via Shortcuts
- 📋 Smart home integration
- 📋 Machine learning personalization
- 📋 Cloud deployment options

---

**Đây là một hệ thống chatbot AI hiện đại với kiến trúc microservices, tích hợp đầy đủ các công nghệ tiên tiến nhất! 🎯**
