# 🛠️ Installation Guide - Smart Assistant Chatbot

Hướng dẫn chi tiết cài đặt và cấu hình Smart Assistant Chatbot.

## 📋 **System Requirements**

### **Minimum Requirements**
- **OS**: Windows 10/11, macOS 10.15+, Ubuntu 18.04+
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **Network**: Stable internet connection
- **Android Device**: Android 5.0+ with USB Debugging

### **Recommended Setup**
- **OS**: Windows 11 or macOS 12+
- **Python**: 3.10+
- **RAM**: 16GB for optimal performance
- **CPU**: Multi-core processor
- **USB**: USB 3.0 ports for device connection

## 🚀 **Quick Installation (5 minutes)**

### **1. Download & Setup**
```bash
# Clone repository
git clone https://github.com/yourusername/smart-assistant-chatbot.git
cd smart-assistant-chatbot

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### **2. Get API Keys**
```bash
# Get Gemini API Key (Free)
# 1. Visit: https://ai.google.dev/
# 2. Sign in with Google account
# 3. Create new project
# 4. Generate API key
# 5. Copy API key

# Configure environment
cp env.example .env
# Edit .env file and add your API key:
GEMINI_API_KEY=your_api_key_here
```

### **3. Setup Android Device**
```bash
# On your Android phone:
# 1. Go to Settings > About Phone
# 2. Tap "Build Number" 7 times
# 3. Go to Settings > Developer Options  
# 4. Enable "USB Debugging"
# 5. Connect phone to computer via USB
# 6. Accept debugging authorization on phone

# Verify connection
python -c "
from services.android_service import AndroidService
service = AndroidService()
print('Device connected:', service.is_connected())
"
```

### **4. Run Application**
```bash
# Start server
python main.py

# Open browser
# Go to: http://localhost:3000
```

## 🔧 **Detailed Installation**

### **Step 1: Python Environment Setup**

#### **Windows**
```powershell
# Install Python from python.org
# Or use Chocolatey
choco install python

# Verify installation
python --version
pip --version

# Create project directory
mkdir smart-assistant
cd smart-assistant

# Clone repository
git clone https://github.com/yourusername/smart-assistant-chatbot.git .

# Setup virtual environment
python -m venv venv
venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

#### **macOS**
```bash
# Install Python via Homebrew
brew install python

# Or use pyenv for version management
brew install pyenv
pyenv install 3.10.0
pyenv global 3.10.0

# Clone and setup
git clone https://github.com/yourusername/smart-assistant-chatbot.git
cd smart-assistant-chatbot
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### **Linux (Ubuntu/Debian)**
```bash
# Install Python and dependencies
sudo apt update
sudo apt install python3 python3-pip python3-venv git

# For audio support
sudo apt install portaudio19-dev python3-pyaudio

# Clone and setup
git clone https://github.com/yourusername/smart-assistant-chatbot.git
cd smart-assistant-chatbot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### **Step 2: Android Development Tools**

#### **Option A: Android Studio (Recommended)**
```bash
# Download Android Studio
# https://developer.android.com/studio

# After installation, SDK tools will be available at:
# Windows: %LOCALAPPDATA%\Android\Sdk\platform-tools\
# macOS: ~/Library/Android/sdk/platform-tools/
# Linux: ~/Android/Sdk/platform-tools/

# Add to PATH environment variable
export PATH=$PATH:~/Android/Sdk/platform-tools/
```

#### **Option B: Standalone Platform Tools**
```bash
# Download platform-tools only
# https://developer.android.com/studio/releases/platform-tools

# Windows
# 1. Download platform-tools-latest-windows.zip
# 2. Extract to C:\platform-tools\
# 3. Add C:\platform-tools\ to PATH

# macOS/Linux
wget https://dl.google.com/android/repository/platform-tools-latest-linux.zip
unzip platform-tools-latest-linux.zip
sudo mv platform-tools /usr/local/
export PATH=$PATH:/usr/local/platform-tools/
```

### **Step 3: Screen Mirroring Setup**

#### **Install Scrcpy**
```bash
# Windows (via Chocolatey)
choco install scrcpy

# Windows (via Winget)
winget install scrcpy

# macOS (via Homebrew)
brew install scrcpy

# Linux (Ubuntu/Debian)
sudo apt install scrcpy

# Manual installation
# Download from: https://github.com/Genymobile/scrcpy/releases
```

### **Step 4: API Configuration**

#### **Gemini API Setup**
```bash
# 1. Visit Google AI Studio
open https://ai.google.dev/

# 2. Create account and project

# 3. Generate API key

# 4. Configure environment
echo "GEMINI_API_KEY=your_api_key_here" > .env
echo "PORT=3000" >> .env
echo "DEBUG=True" >> .env
```

#### **Optional: Speech API Setup**
```bash
# For enhanced voice recognition (optional)
# Google Cloud Speech-to-Text API
# 1. Visit: https://cloud.google.com/speech-to-text
# 2. Create service account
# 3. Download credentials JSON
# 4. Set environment variable:
export GOOGLE_APPLICATION_CREDENTIALS="path/to/credentials.json"
```

### **Step 5: Device Connection**

#### **Android Phone Setup**
```bash
# Enable Developer Options
# 1. Settings > About Phone
# 2. Tap "Build Number" 7 times
# 3. Enter device PIN/password

# Enable USB Debugging
# 1. Settings > Developer Options
# 2. Enable "USB Debugging"
# 3. Enable "Stay Awake" (optional)

# Connect and Authorize
# 1. Connect phone via USB cable
# 2. Select "File Transfer" mode
# 3. Accept debugging authorization popup
# 4. Check "Always allow from this computer"
```

#### **Verify Connection**
```bash
# Test ADB connection
adb devices
# Should show: device_id    device

# Test app installation
adb shell pm list packages | grep facebook
# Should show Facebook if installed

# Test system commands
adb shell svc wifi enable
adb shell svc wifi disable
```

## 🧪 **Testing Installation**

### **1. Basic Functionality Test**
```bash
# Start server
python main.py

# In another terminal, test API
curl -X GET http://localhost:3000/health
# Should return: {"status": "healthy", "services": {...}}

# Test chat endpoint
curl -X POST http://localhost:3000/universal-chat \
     -H "Content-Type: application/json" \
     -d '{"message": "mấy giờ rồi?"}'
```

### **2. Device Control Test**
```bash
# Test WiFi control
curl -X POST http://localhost:3000/universal-chat \
     -H "Content-Type: application/json" \
     -d '{"message": "bật wifi"}'

# Check WiFi status on phone
adb shell dumpsys wifi | grep "Wi-Fi is"
```

### **3. Voice Control Test**
```bash
# Open web interface
open http://localhost:3000

# Click microphone button
# Say: "Mở camera"
# Should open camera app on phone
```

### **4. Screen Mirroring Test**
```bash
# Start scrcpy
scrcpy --max-size 1024 --video-bit-rate 2M

# Should display phone screen in new window
# Test commands and see real-time changes
```

## 🔧 **Advanced Configuration**

### **Performance Tuning**
```bash
# config.py modifications
DEBUG = False                    # Production mode
LOG_LEVEL = "WARNING"           # Reduce logging
ADB_TIMEOUT = 5                 # Command timeout
SCREENSHOT_INTERVAL = 3         # Screenshot frequency
```

### **Custom App Mappings**
```python
# services/android_service.py
CUSTOM_APP_MAPPING = {
    "my_app": "com.company.myapp",
    "custom_browser": "com.custom.browser"
}
```

### **Voice Recognition Tuning**
```python
# services/voice_service.py
ENERGY_THRESHOLD = 300          # Microphone sensitivity
PAUSE_THRESHOLD = 0.8          # Pause detection
PHRASE_THRESHOLD = 0.3         # Phrase detection
```

## 🚨 **Common Issues & Solutions**

### **Issue: ADB Not Found**
```bash
# Solution 1: Install Android Studio
# Solution 2: Download platform-tools manually
# Solution 3: Use package manager
winget install adb  # Windows
brew install android-platform-tools  # macOS
```

### **Issue: Device Not Authorized**
```bash
# Solution:
adb kill-server
adb start-server
# Reconnect phone and accept authorization
```

### **Issue: Gemini API Quota Exceeded**
```bash
# Solution 1: Wait for quota reset (daily)
# Solution 2: Upgrade to paid plan
# Solution 3: Use fallback mode (rule-based)
```

### **Issue: Voice Recognition Not Working**
```bash
# Solution 1: Check browser permissions
# Solution 2: Use HTTPS (required for some browsers)
# Solution 3: Test with different browsers
# Solution 4: Check microphone hardware
```

### **Issue: App Not Opening**
```bash
# Check if app is installed
adb shell pm list packages | grep app_name

# Check app package name
adb shell pm list packages | grep -i facebook

# Test manual launch
adb shell am start -n com.facebook.katana/.LoginActivity
```

## 🔄 **Update & Maintenance**

### **Updating the Application**
```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart server
python main.py
```

### **Backup Configuration**
```bash
# Backup important files
cp .env .env.backup
cp -r logs/ logs_backup/

# Export conversation memory (if implemented)
curl http://localhost:3000/export-conversations > conversations.json
```

### **Performance Monitoring**
```bash
# Check system resources
python -c "
import psutil
print(f'CPU: {psutil.cpu_percent()}%')
print(f'Memory: {psutil.virtual_memory().percent}%')
"

# Monitor API usage
curl http://localhost:3000/ai-insights
```

## 📞 **Getting Help**

### **Documentation**
- **📖 README.md** - Quick start guide
- **🏗️ ARCHITECTURE.md** - System architecture
- **📚 TECHNICAL_DOCUMENTATION.md** - Detailed technical specs
- **🤝 CONTRIBUTING.md** - Contribution guidelines

### **Community Support**
- **💬 GitHub Discussions** - General questions
- **🐛 GitHub Issues** - Bug reports
- **📧 Email Support** - Direct contact
- **📱 Discord/Telegram** - Real-time chat (if available)

---

**🎉 Congratulations! You're ready to use Smart Assistant Chatbot!**

Next: Check out the [User Guide](USER_GUIDE.md) for detailed usage instructions.
