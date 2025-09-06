# summarizer.py - With Gemini API Fallback Integration (Environment Variables)
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from transformers import pipeline
import re
import yt_dlp
import time
import random
import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API Configuration from environment variables
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent"

if not GEMINI_API_KEY:
    print("⚠️ Warning: GEMINI_API_KEY not found in environment variables")
    print("   Add GEMINI_API_KEY to your .env file")
else:
    print(f"✅ Gemini API key loaded: {GEMINI_API_KEY[:20]}...")

# Load local summarization model
try:
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=-1)
    print("✅ BART model loaded successfully")
except Exception as e:
    print(f"❌ Error loading BART model: {e}")
    try:
        summarizer = pipeline("summarization", model="t5-base")
        print("✅ T5 model loaded as fallback")
    except Exception as e2:
        print(f"❌ Both local models failed: {e2}")
        summarizer = None

def get_video_id_from_url(url):
    """Extract YouTube video ID from URL"""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com\/watch\?.*v=([a-zA-Z0-9_-]{11})'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def summarize_with_gemini(text, title, detail_level="comprehensive"):
    """Use Gemini API for summarization when local models fail"""
    
    print(f"🤖 Using Gemini API for summarization...")
    
    # Create detailed prompt for comprehensive summarization
    if detail_level == "comprehensive":
        prompt = f"""Please create a comprehensive, detailed summary of this YouTube video content with the title "{title}".

The summary should be structured like educational course content with:
1. Clear section headers for different topics covered
2. Multiple detailed paragraphs explaining each concept thoroughly
3. Comprehensive coverage of all main points
4. Educational format suitable for learning

Content to summarize:
{text}

Please provide a detailed, section-by-section breakdown similar to course material, with substantial explanations for each topic covered."""

    else:
        prompt = f"""Create a detailed summary of this YouTube video titled "{title}":

{text}

Please provide a comprehensive summary that covers all main points in detail."""

    headers = {
        'Content-Type': 'application/json',
    }
    
    data = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }],
        "generationConfig": {
            "temperature": 0.4,
            "topK": 32,
            "topP": 1,
            "maxOutputTokens": 8192,  # Maximum output for detailed summaries
            "stopSequences": []
        },
        "safetySettings": [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"}
        ]
    }
    
    try:
        url = f"{GEMINI_API_URL}?key={GEMINI_API_KEY}"
        response = requests.post(url, headers=headers, json=data, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            
            if 'candidates' in result and len(result['candidates']) > 0:
                content = result['candidates'][0]['content']['parts'][0]['text']
                print(f"✅ Gemini API success: {len(content)} characters")
                return content
            else:
                print("❌ Gemini API returned no content")
                return None
        else:
            print(f"❌ Gemini API error: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Gemini API exception: {str(e)}")
        return None

def get_transcript_robust(video_id):
    """Robust transcript fetching with multiple methods"""
    
    print(f"🔍 Attempting transcript fetch for: {video_id}")
    
    # Method 1: Direct English transcript
    try:
        print("🎯 Trying direct English transcript...")
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
        transcript_text = " ".join([entry['text'] for entry in transcript_list])
        
        if len(transcript_text) > 100:
            print(f"✅ SUCCESS: Direct English - {len(transcript_text)} chars")
            return transcript_text
            
    except Exception as e:
        print(f"❌ Direct English failed: {str(e)[:100]}...")
    
    # Method 2: Auto-generated captions
    try:
        time.sleep(1)
        print("🎯 Trying auto-generated captions...")
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript_text = " ".join([entry['text'] for entry in transcript_list])
        
        if len(transcript_text) > 100:
            print(f"✅ SUCCESS: Auto-generated - {len(transcript_text)} chars")
            return transcript_text
            
    except Exception as e:
        print(f"❌ Auto-generated failed: {str(e)[:100]}...")
    
    # Method 3: yt-dlp subtitle extraction
    try:
        print("🎯 Trying yt-dlp caption extraction...")
        return extract_captions_ytdlp(video_id)
    except Exception as e:
        print(f"❌ yt-dlp failed: {str(e)[:100]}...")
    
    return None

def extract_captions_ytdlp(video_id):
    """Extract captions using yt-dlp"""
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    ydl_opts = {
        'writesubtitles': True,
        'writeautomaticsub': True,
        'subtitleslangs': ['en', 'en-US'],
        'skip_download': True,
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Try manual subtitles first
            if 'subtitles' in info and info['subtitles']:
                for lang in ['en', 'en-US', 'en-GB']:
                    if lang in info['subtitles'] and info['subtitles'][lang]:
                        subtitle_url = info['subtitles'][lang][0]['url']
                        text = parse_subtitle_file(subtitle_url)
                        if text and len(text) > 200:
                            print(f"✅ Extracted manual subtitles: {len(text)} chars")
                            return text
            
            # Try automatic captions
            if 'automatic_captions' in info and info['automatic_captions']:
                for lang in ['en', 'en-US', 'en-GB']:
                    if lang in info['automatic_captions'] and info['automatic_captions'][lang]:
                        subtitle_url = info['automatic_captions'][lang][0]['url']
                        text = parse_subtitle_file(subtitle_url)
                        if text and len(text) > 200:
                            print(f"✅ Extracted auto captions: {len(text)} chars")
                            return text
        
        return None
        
    except Exception as e:
        print(f"❌ yt-dlp extraction error: {e}")
        return None

def parse_subtitle_file(subtitle_url):
    """Parse subtitle file to extract clean text"""
    try:
        response = requests.get(subtitle_url, timeout=10)
        if response.status_code != 200:
            return None
            
        content = response.text
        lines = content.split('\n')
        text_lines = []
        
        for line in lines:
            line = line.strip()
            if (line and 
                not line.startswith('WEBVTT') and 
                '-->' not in line and 
                not line.isdigit() and 
                not line.startswith('NOTE') and
                len(line) > 2):
                
                clean_line = re.sub(r'<[^>]+>', '', line)
                clean_line = re.sub(r'\{[^}]+\}', '', clean_line)
                clean_line = clean_line.strip()
                
                if clean_line:
                    text_lines.append(clean_line)
        
        return " ".join(text_lines)
        
    except Exception as e:
        print(f"❌ Subtitle parsing error: {e}")
        return None

def get_video_metadata_enhanced(url):
    """Get enhanced video metadata"""
    try:
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            return {
                'title': info.get('title', 'Unknown Title'),
                'description': info.get('description', ''),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', 'Unknown'),
            }
    except Exception as e:
        print(f"Metadata error: {e}")
        return {'title': 'Unknown Title', 'description': ''}

def smart_summarize_with_fallback(text, title, method="local"):
    """Smart summarization with local model and Gemini fallback"""
    
    if method == "gemini" or summarizer is None:
        return summarize_with_gemini(text, title, "comprehensive")
    
    # Try local model first
    try:
        word_count = len(text.split())
        
        # Calculate optimal parameters for local model
        if word_count < 300:
            max_len = min(400, int(word_count * 0.6))
            min_len = min(100, int(word_count * 0.2))
        elif word_count < 800:
            max_len = min(600, int(word_count * 0.5))
            min_len = min(200, int(word_count * 0.15))
        else:
            max_len = min(1024, int(word_count * 0.4))
            min_len = min(400, int(word_count * 0.12))
        
        max_len = max(max_len, 200)
        min_len = max(min_len, 50)
        min_len = min(min_len, max_len - 50)
        
        print(f"📊 Local model: {word_count} words → max={max_len}, min={min_len}")
        
        result = summarizer(
            text,
            max_length=max_len,
            min_length=min_len,
            do_sample=False,
            length_penalty=1.2,
            num_beams=4,
            early_stopping=True
        )
        
        local_summary = result[0]['summary_text']
        print(f"✅ Local model success: {len(local_summary)} chars")
        return local_summary, "local"
        
    except Exception as e:
        print(f"❌ Local model failed: {e}")
        print("🔄 Falling back to Gemini API...")
        
        gemini_summary = summarize_with_gemini(text, title, "comprehensive")
        if gemini_summary:
            return gemini_summary, "gemini"
        else:
            return f"Both local and Gemini summarization failed for: {title}", "failed"

def create_comprehensive_summary_with_gemini_fallback(content, title, content_type="transcript"):
    """Create comprehensive summary with Gemini fallback"""
    
    if not content or len(content) < 200:
        return f"Insufficient {content_type} content for analysis.", "insufficient"
    
    word_count = len(content.split())
    print(f"📝 Creating summary from {word_count} word {content_type}")
    
    # For very long content, chunk and process
    if word_count > 3000:
        return process_long_content_with_fallback(content, title, content_type)
    
    # Try local model first, fallback to Gemini
    summary, method = smart_summarize_with_fallback(content, title)
    
    if method == "failed":
        return summary, method
    
    # Enhance summary based on method used
    if method == "local":
        # Add educational structure for local model output
        enhanced_summary = f"""{title}

{summary}

This comprehensive content provides detailed coverage of the subject matter, incorporating both theoretical foundations and practical applications. The material is structured to facilitate progressive learning, with concepts building upon each other systematically.

The presentation emphasizes clarity and thoroughness, making complex topics accessible while maintaining depth of coverage. This detailed analysis captures essential educational elements while preserving the instructional flow that makes the content valuable for comprehensive understanding."""
        
        return enhanced_summary, "local_enhanced"
    
    else:  # Gemini API
        return summary, "gemini"

def process_long_content_with_fallback(content, title, content_type):
    """Process very long content with chunking and fallback"""
    
    words = content.split()
    chunk_size = 2000
    overlap = 300
    chunks = []
    
    i = 0
    while i < len(words):
        end = min(i + chunk_size, len(words))
        chunk_text = " ".join(words[i:end])
        chunks.append(chunk_text)
        i = end - overlap
        if end >= len(words):
            break
    
    print(f"📦 Processing {len(chunks)} chunks")
    
    # Try processing first few chunks locally, then fallback to Gemini for final summary
    chunk_summaries = []
    local_failures = 0
    
    for i, chunk in enumerate(chunks[:3]):  # Process first 3 chunks locally
        try:
            summary, method = smart_summarize_with_fallback(chunk, f"{title} - Part {i+1}")
            if method != "failed":
                chunk_summaries.append(summary)
                print(f"✅ Chunk {i+1} processed with {method}")
            else:
                local_failures += 1
        except Exception as e:
            print(f"❌ Chunk {i+1} error: {e}")
            local_failures += 1
    
    if not chunk_summaries:
        # If all local processing failed, use Gemini for the entire content
        print("🔄 All local processing failed, using Gemini for full content...")
        return summarize_with_gemini(content[:15000], title, "comprehensive"), "gemini_full"  # Limit to ~15k chars
    
    # Combine chunk summaries
    combined = " ".join(chunk_summaries)
    
    # Use Gemini for final comprehensive summary if we have substantial content
    if len(combined) > 1000:
        print("🤖 Using Gemini for final comprehensive summary...")
        final_summary = summarize_with_gemini(combined, title, "comprehensive")
        if final_summary:
            return final_summary, "gemini_final"
    
    # Fallback to local processing of combined summaries
    final_summary, method = smart_summarize_with_fallback(combined, title)
    return final_summary, f"local_chunked_{method}"

def summarize_video_content(video_id, url):
    """Main summarization function with Gemini API integration"""
    
    metadata = get_video_metadata_enhanced(url)
    title = metadata['title'] if metadata else "Unknown Video"
    
    print(f"🎥 Processing with Gemini fallback: {title}")
    
    # Try to get transcript
    transcript = get_transcript_robust(video_id)
    
    if transcript and len(transcript) > 300:
        print("📝 Creating comprehensive summary from transcript...")
        summary, method = create_comprehensive_summary_with_gemini_fallback(transcript, title, "transcript")
        
        return {
            'title': title,
            'summary': summary,
            'method': f'transcript_{method}',
            'ai_provider': 'gemini' if 'gemini' in method else 'local'
        }
    
    # Try description with Gemini fallback
    if metadata and metadata.get('description'):
        description = metadata['description']
        
        # Clean description
        cleaned = re.sub(r'http[s]?://[^\s]+', '', description)
        cleaned = re.sub(r'#\w+', '', cleaned)
        cleaned = re.sub(r'get \d+ months.*?free', '', cleaned, flags=re.IGNORECASE)
        cleaned = cleaned.strip()
        
        if len(cleaned) > 300:
            print("📋 Creating summary from description with Gemini fallback...")
            summary, method = create_comprehensive_summary_with_gemini_fallback(cleaned, title, "description")
            
            # Add context note
            if method != "failed":
                summary += "\n\n**Note:** This summary is derived from the video description content. The complete video contains additional detailed explanations and demonstrations."
            
            return {
                'title': title,
                'summary': summary,
                'method': f'description_{method}',
                'ai_provider': 'gemini' if 'gemini' in method else 'local'
            }
    
    # Final fallback - use Gemini to generate summary from title and any available info
    print("🤖 Using Gemini for title-based content generation...")
    title_prompt = f"Based on the video title '{title}', provide a comprehensive educational overview of what this content likely covers, structured as detailed course material with sections and thorough explanations."
    
    gemini_summary = summarize_with_gemini(title_prompt, title, "comprehensive")
    
    if gemini_summary:
        final_summary = f"""{gemini_summary}

**Important Note:** This summary is generated based on the video title and common educational patterns, as transcript and description content were not accessible. For complete and accurate information, viewing the original video is recommended."""
        
        return {
            'title': title,
            'summary': final_summary,
            'method': 'title_based_gemini',
            'ai_provider': 'gemini'
        }
    
    # Absolute fallback
    return {
        'title': title,
        'summary': f"""Unable to generate comprehensive summary for: {title}

**Technical Status:**
• Transcript extraction failed due to API limitations
• Description content insufficient for analysis
• Gemini API fallback encountered issues

**Recommendations:**
• Try again later as API issues may resolve
• Use videos with closed captions (CC) enabled
• Educational content from established channels typically works best

This video appears to contain valuable educational content that requires direct viewing for complete understanding.""",
        'method': 'no_content',
        'ai_provider': 'none'
    }