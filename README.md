# 🎬 YouTube Video Summarizer

![Dashboard](images/dash.png)

> Transform lengthy YouTube videos into comprehensive, educational summaries with AI-powered intelligence.

A YouTube video summarization tool that extracts transcripts and generates detailed, sectioned summaries using multiple AI models including local BART/T5 and Google Gemini API.

## ✨ Features

- 🎯 **Multi-Source Transcript Extraction**: YouTube API, auto-generated captions, yt-dlp
- 🤖 **Dual AI Integration**: Local BART/T5 models + Google Gemini API fallback
- 📊 **Sectioned Summaries**: Educational-style summaries with clear headers
- 🔄 **Smart Fallback System**: Automatic switching between sources and AI providers
- 🔒 **Secure Configuration**: Environment-based API key management

## 🏗️ Technology Stack

- **Backend**: Python Flask
- **AI Models**: BART, T5 (Local) + Google Gemini API (Cloud)
- **Video Processing**: yt-dlp, youtube-transcript-api
- **Environment**: python-dotenv

## 🚀 Quick Setup

### Prerequisites
- Python 3.8+
- Google Gemini API key

### Installation

```bash
# 1. Clone repository
git clone https://github.com/yourusername/youtube-summarizer.git
cd youtube-summarizer

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
echo "GEMINI_API_KEY=your-api-key-here" >> .env

# 5. Run application
python app.py
```

🎉 Server running at `http://localhost:5000`

## 📱 User Interface

### Login Page
![Login](images/login.png)

### Processing History
![History](images/history.png)

### Pre-Dashboard View
![Pre-Dashboard](images/predash.png)

## 🔌 API Usage

### Summarize Video
```http
POST /api/summarize
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

### Response
```json
{
  "title": "Video Title",
  "summary": "Comprehensive sectioned summary...",
  "method": "transcript_local|transcript_gemini",
  "ai_provider": "local|gemini"
}
```

## 🔧 Configuration

Create `.env` file:
```bash
# Required
GEMINI_API_KEY=your-gemini-api-key-here

# Optional
FLASK_ENV=development
FLASK_DEBUG=True
```

## 🛠️ Troubleshooting

- **API Errors**: System auto-handles with multiple fallback methods
- **Missing Transcripts**: Multiple extraction methods ensure coverage
- **Model Issues**: Automatic fallback to Gemini API

Check system health:
```bash
curl http://localhost:5000/api/health
```

## 📁 Project Structure

```
youtube-summarizer/
├── backend/
│   ├── app.py              # Flask application
│   ├── summarizer.py       # AI summarization logic
│   ├── requirements.txt    # Dependencies
│   └── .env               # Environment variables
├── frontend/               # UI components
├── images/                # Screenshots
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -m 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Hugging Face** - Transformers library
- **Google AI** - Gemini API
- **YouTube** - Transcript API
- **yt-dlp** - Video processing

---

<div align="center">
  <p><strong>Made with ❤️ for the developer community</strong></p>
  <p>⭐ Star this repo if you find it helpful!</p>
</div>
