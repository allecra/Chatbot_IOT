# 🤝 Contributing to Smart Assistant Chatbot

Cảm ơn bạn quan tâm đến việc đóng góp cho dự án! Chúng tôi hoan nghênh mọi đóng góp từ cộng đồng.

## 📋 **Table of Contents**
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contribution Guidelines](#contribution-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)

## 📜 **Code of Conduct**

Dự án này tuân thủ [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). Bằng việc tham gia, bạn đồng ý tuân theo các quy tắc này.

## 🚀 **Getting Started**

### **Types of Contributions**
- 🐛 **Bug fixes**
- ✨ **New features**
- 📚 **Documentation improvements**
- 🧪 **Test coverage**
- 🎨 **UI/UX improvements**
- 🌐 **Internationalization**

### **What We're Looking For**
- **Android device support** improvements
- **Voice recognition** enhancements
- **AI model** optimizations
- **New language** support
- **iOS integration** (Shortcuts)
- **Smart home** device control

## 💻 **Development Setup**

### **1. Fork & Clone**
```bash
# Fork the repository on GitHub
# Clone your fork
git clone https://github.com/yourusername/smart-assistant-chatbot.git
cd smart-assistant-chatbot

# Add upstream remote
git remote add upstream https://github.com/originalowner/smart-assistant-chatbot.git
```

### **2. Environment Setup**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Setup pre-commit hooks
pre-commit install
```

### **3. Configuration**
```bash
# Copy environment template
cp env.example .env

# Add your API keys
GEMINI_API_KEY=your_key_here
```

### **4. Run Tests**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=services --cov-report=html

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
```

## 📝 **Contribution Guidelines**

### **Code Style**
- Follow **PEP 8** for Python code
- Use **type hints** for all functions
- Add **docstrings** for public methods
- Maximum line length: **88 characters**
- Use **black** for code formatting

### **Commit Messages**
```bash
# Format: type(scope): description
feat(voice): add multi-language support
fix(android): resolve ADB connection issues
docs(readme): update installation guide
test(ai): add unit tests for intent service
refactor(api): improve error handling
```

### **Branch Naming**
```bash
feature/voice-multi-language
bugfix/adb-connection-timeout
docs/api-documentation
test/integration-coverage
```

## 🔍 **Pull Request Process**

### **Before Submitting**
1. **Update your fork**
   ```bash
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

2. **Create feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make changes**
   - Write code
   - Add tests
   - Update documentation

4. **Test thoroughly**
   ```bash
   pytest
   python main.py  # Manual testing
   ```

5. **Commit changes**
   ```bash
   git add .
   git commit -m "feat(scope): description"
   ```

### **Pull Request Template**
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed
- [ ] No breaking changes

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

## 🐛 **Issue Reporting**

### **Bug Reports**
```markdown
**Bug Description**
Clear description of the bug

**Steps to Reproduce**
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Environment**
- OS: Windows 10
- Python: 3.9
- Browser: Chrome 96
- Android: 12

**Additional Context**
Screenshots, logs, etc.
```

### **Feature Requests**
```markdown
**Feature Description**
Clear description of the proposed feature

**Use Case**
Why is this feature needed?

**Proposed Solution**
How should this feature work?

**Alternatives Considered**
Other solutions you've considered

**Additional Context**
Mockups, examples, etc.
```

## 🧪 **Testing Guidelines**

### **Unit Tests**
```python
# Test structure
tests/
├── unit/
│   ├── test_gemini_service.py
│   ├── test_intent_service.py
│   ├── test_android_service.py
│   └── test_voice_service.py
├── integration/
│   ├── test_api_endpoints.py
│   ├── test_device_integration.py
│   └── test_ai_pipeline.py
└── fixtures/
    ├── sample_audio.wav
    ├── mock_responses.json
    └── test_data.py
```

### **Test Requirements**
- **Coverage**: Minimum 80% code coverage
- **Isolation**: Tests should not depend on external services
- **Mocking**: Mock external APIs (Gemini, Speech)
- **Fixtures**: Use consistent test data
- **Documentation**: Test cases should be self-documenting

## 📚 **Documentation Standards**

### **Code Documentation**
```python
def analyze_intent(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze user intent from natural language message.
    
    Args:
        message: User input text
        context: Conversation context including history and user preferences
        
    Returns:
        Dictionary containing:
        - intent: Classified intent type
        - confidence: Confidence score (0.0-1.0)
        - entities: Extracted entities
        - reasoning: AI reasoning process
        
    Raises:
        APIError: When Gemini API is unavailable
        ValidationError: When input is invalid
        
    Examples:
        >>> analyze_intent("Gọi điện cho mẹ", {})
        {'intent': 'call', 'confidence': 0.95, 'entities': {'contact': 'mẹ'}}
    """
```

### **API Documentation**
- Use **OpenAPI/Swagger** specifications
- Include **request/response examples**
- Document **error codes** and messages
- Provide **curl examples**
- Add **rate limiting** information

## 🎯 **Development Priorities**

### **High Priority**
1. **iOS Support** - Shortcuts integration
2. **Voice Accuracy** - Better speech recognition
3. **Smart Home** - IoT device control
4. **Performance** - Response time optimization

### **Medium Priority**
1. **Multi-user** support
2. **Custom commands** creation
3. **Webhook** integrations
4. **Analytics** dashboard

### **Low Priority**
1. **Mobile app** companion
2. **Plugin system**
3. **Enterprise features**
4. **Cloud deployment** templates

## 🏆 **Recognition**

Contributors will be recognized in:
- **README.md** contributors section
- **Release notes** for significant contributions
- **GitHub contributors** page
- **Special thanks** in documentation

## 📞 **Getting Help**

- **💬 Discussions**: Use GitHub Discussions for questions
- **🐛 Issues**: Create issues for bugs
- **📧 Email**: contact@smartassistant.dev
- **📖 Wiki**: Check project wiki for detailed guides

---

**Thank you for contributing to Smart Assistant Chatbot! 🚀**
