# YouTube Video Summarizer

A comprehensive YouTube video summarization tool that extracts transcripts and generates detailed, sectioned summaries using multiple AI models including local BART/T5 and Google Gemini API.

## Features

- 🎯 **Multi-Source Transcript Extraction**: Fetches transcripts from YouTube API, auto-generated captions, and yt-dlp
- 🤖 **Dual AI Integration**: Uses local BART/T5 models with Google Gemini API fallback for enhanced reliability
- 📊 **Sectioned Summaries**: Creates educational-style summaries with clear section headers and detailed explanations
- 🔄 **Smart Fallback System**: Automatically switches between transcript sources and AI providers for maximum success
- 🔒 **Secure API Key Management**: Environment variable configuration for API keys
- 📈 **Comprehensive Error Handling**: Robust error management with multiple extraction methods

## Technology Stack

- **Backend**: Python Flask
- **AI Models**: 
  - Local: BART, T5 (Transformers)
  - Cloud: Google Gemini API
- **Video Processing**: yt-dlp, youtube-transcript-api
- **Environment Management**: python-dotenv

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Google Gemini API key

### Setup Instructions

1. **Clone the Repository**
   ```bash
   git clone <your-repository-url>
   cd youtube-summarizer
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env and add your Gemini API key
   GEMINI_API_KEY=your-gemini-api-key-here
   ```

5. **Start the Application**
   ```bash
   python app.py
   ```

The server will start on `http://localhost:5000`

## API Endpoints

### Health Check
```http
GET /api/health
```
Returns the status of all services and API configurations.

### Summarize Video
```http
POST /api/summarize
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

**Response:**
```json
{
  "title": "Video Title",
  "summary": "Comprehensive sectioned summary...",
  "method": "transcript_local|transcript_gemini|description_gemini",
  "ai_provider": "local|gemini",
  "message": "Summary creation method description"
}
```

## How It Works

### Smart Processing Pipeline

1. **Transcript Extraction (Priority Order)**:
   - Direct YouTube API transcript
   - Auto-generated captions
   - yt-dlp subtitle extraction
   - Manual subtitle file parsing

2. **AI Processing (Fallback System)**:
   - **Local Models First**: BART/T5 for fast, free processing
   - **Gemini Fallback**: When local models fail or for enhanced quality
   - **Description Analysis**: When transcripts aren't available
   - **Title-based Generation**: As a last resort

3. **Summary Generation**:
   - Creates educational-style sections
   - Detailed explanations for each topic
   - Comprehensive coverage of all content
   - Structured format with clear headers

### Example Output Format

```
Introduction to Python Course
The instructor introduces themselves as Mosh and outlines their role in teaching a comprehensive Python course. The course aims to cover all essential concepts needed to begin programming in Python...

Installing Python and Development Environment  
Mosh instructs viewers to download Python by visiting python.org and navigating to the downloads section. He guides users through the installation process...

Creating Your First Python Program
Mosh leads viewers in creating their first Python program, which involves printing their name to the terminal...
```

## Configuration

### Environment Variables (.env)

```env
# Required
GEMINI_API_KEY=your-gemini-api-key-here

# Optional Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
```

### Model Parameters

The system automatically optimizes parameters based on content:
- **Max Length**: Up to 1024 tokens for comprehensive summaries
- **Min Length**: 400 tokens for substantial detail
- **Section Size**: 1500 characters for logical content division
- **Overlap**: 200 characters to maintain context

## Troubleshooting

### Common Issues

1. **"No element found" XML parsing errors**
   - The system automatically handles these with multiple fallback methods
   - Gemini API provides additional reliability

2. **API Rate Limiting**
   - Built-in rate limiting and retry logic
   - Smart delays between requests

3. **Missing Transcripts**
   - Multiple extraction methods ensure maximum coverage
   - Gemini can generate summaries from titles and descriptions

4. **Model Loading Issues**
   - Automatic fallback to Gemini API if local models fail
   - Clear error messages for debugging

### Health Check Endpoint

Use `/api/health` to diagnose system status:
```bash
curl http://localhost:5000/api/health
```

## 🏗️ Development

### Project Architecture
```
youtube-summarizer/
├── 📁 backend/
│   ├── 🐍 app.py              # Flask application & API routes
│   ├── 🧠 summarizer.py       # Core AI summarization logic
│   ├── 📦 requirements.txt    # Python dependencies
│   ├── 🔐 .env                # Environment variables (gitignored)
│   ├── 📝 .env.example        # Environment template
│   └── 🚫 .gitignore          # Version control exclusions
├── 📚 README.md               # This documentation
├── 📄 LICENSE                 # Project license
└── 🔧 setup.py                # Package configuration (optional)
```

### 🔧 Core Components

#### **app.py** - API Server
- Flask application setup and configuration
- RESTful endpoint definitions (`/api/health`, `/api/summarize`)
- Request validation and error handling
- CORS configuration for web integration

#### **summarizer.py** - AI Engine
- Multi-model AI orchestration (BART, T5, Gemini)
- Transcript extraction pipeline
- Smart fallback logic implementation
- Content processing and formatting

### 🚀 Adding New Features

#### **🤖 Integrate New AI Models**
```python
# In summarizer.py -> create_summary()
def create_summary(content, method="auto"):
    if method == "your_new_model":
        return your_model_implementation(content)
    # Add to existing fallback chain
```

#### **📺 Add New Video Sources**
```python
# In summarizer.py -> get_transcript()
def get_transcript(video_id, source="youtube"):
    if source == "vimeo":
        return extract_vimeo_transcript(video_id)
    # Extend existing extraction methods
```

#### **📝 Custom Summary Formats**
```python
# Modify prompt templates in create_summary()
EDUCATIONAL_PROMPT = """
Create a [YOUR_FORMAT] summary with:
- Custom section headers
- Specific detail level
- Target audience considerations
"""
```

### 🧪 Testing

```bash
# Run basic functionality tests
python -m pytest tests/

# Test specific video types
python test_videos.py --educational
python test_videos.py --technical
python test_videos.py --multilingual

# Performance benchmarking
python benchmark.py --concurrent-users 10
```

### 📊 Monitoring & Logging

```python
# Add to your .env for detailed logging
FLASK_DEBUG=True
LOG_LEVEL=DEBUG
LOG_FILE=app.log

# Monitor API performance
tail -f app.log | grep "processing_time"
```

## 🔐 Security

### 🛡️ Security Features

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| **API Key Security** | Environment variables only | No credentials in code |
| **Input Validation** | URL format checking | Prevents malicious inputs |
| **Error Sanitization** | Clean error messages | No sensitive data exposure |
| **Memory Management** | In-memory processing only | No persistent data storage |
| **Rate Limiting** | Request throttling | Prevents abuse |

### 🔒 Production Deployment Checklist

- [ ] Set `FLASK_ENV=production`
- [ ] Configure proper logging levels
- [ ] Use HTTPS for all communications
- [ ] Implement API rate limiting
- [ ] Set up monitoring and alerting
- [ ] Configure backup API keys
- [ ] Review and rotate secrets regularly

## 🤝 Contributing

We welcome contributions! Here's how to get started:

### 🌟 Ways to Contribute

- 🐛 **Bug Reports**: Found an issue? [Open an issue](https://github.com/yourusername/youtube-summarizer/issues)
- 💡 **Feature Requests**: Have an idea? [Start a discussion](https://github.com/yourusername/youtube-summarizer/discussions)
- 🔧 **Code Contributions**: Submit pull requests with improvements
- 📚 **Documentation**: Help improve our docs and examples
- 🧪 **Testing**: Add test cases for better coverage

### 📝 Development Process

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/amazing-feature`
3. **Commit** your changes: `git commit -m 'Add amazing feature'`
4. **Push** to branch: `git push origin feature/amazing-feature`
5. **Open** a Pull Request

### 🎯 Contribution Guidelines

- Write clear, commented code
- Add tests for new features
- Update documentation as needed
- Follow Python PEP 8 style guidelines
- Ensure backwards compatibility

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

### What this means:
- ✅ Commercial use allowed
- ✅ Modification allowed  
- ✅ Distribution allowed
- ✅ Private use allowed
- ❓ Warranty and liability limitations apply

## 🙏 Acknowledgments

Special thanks to the amazing open-source community:

- **[Hugging Face](https://huggingface.co/)** - For the incredible Transformers library and pre-trained models
- **[Google AI](https://ai.google.dev/)** - For the powerful Gemini API that enhances our summaries
- **[YouTube](https://developers.google.com/youtube)** - For the transcript API that makes this possible
- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** - For robust video processing capabilities
- **[Flask](https://flask.palletsprojects.com/)** - For the lightweight, powerful web framework

### 🌟 Inspiration

This project was inspired by the need for better educational content consumption and the desire to make lengthy video content more accessible to learners worldwide.

---

<div align="center">
  <p><strong>Made with ❤️ for the developer community</strong></p>
  <p>
    <a href="#-youtube-video-summarizer">Back to Top</a> •
    <a href="https://github.com/yourusername/youtube-summarizer/issues">Report Bug</a> •
    <a href="https://github.com/yourusername/youtube-summarizer/discussions">Request Feature</a>
  </p>
</div>
