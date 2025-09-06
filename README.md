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

## Development

### Project Structure

```
youtube-summarizer/
├── backend/
│   ├── app.py              # Flask application
│   ├── summarizer.py       # Core summarization logic
│   ├── requirements.txt    # Python dependencies
│   ├── .env               # Environment variables (not in git)
│   ├── .env.example       # Environment template
│   └── .gitignore         # Git ignore file
└── README.md
```

### Adding New Features

1. **New AI Models**: Add to the `create_summary()` function in `summarizer.py`
2. **New Transcript Sources**: Extend the `get_transcript()` method
3. **Custom Formatting**: Modify the summary generation prompts

## Security

- API keys are stored in environment variables
- `.env` file is excluded from version control
- No sensitive data in source code
- Safe error handling prevents information leakage

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add your changes with tests
4. Update documentation
5. Submit a pull request

## License

[Add your license information here]

## Support

For issues and questions:
- Check the troubleshooting section
- Review API health status at `/api/health`
- Ensure all environment variables are properly set

## Acknowledgments

- YouTube Transcript API for transcript extraction
- Hugging Face Transformers for local AI models
- Google Gemini API for cloud AI processing
- yt-dlp for robust video processing
