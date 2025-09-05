# summarizer.py - Updated with better error handling
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from transformers import pipeline
import re
import yt_dlp

# Load summarization model (downloads on first use)
try:
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
    print("✅ BART model loaded successfully")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    # Fallback to T5
    summarizer = pipeline("summarization", model="t5-base")
    print("✅ T5 model loaded as fallback")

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

def get_transcript_multiple_methods(video_id):
    """Try multiple methods to get transcript"""
    
    # Method 1: Try different language codes
    language_codes = ['en', 'en-US', 'en-GB', 'auto', 'a.en']
    
    for lang in language_codes:
        try:
            print(f"🔍 Trying transcript in language: {lang}")
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=[lang])
            transcript_text = " ".join([entry['text'] for entry in transcript_list])
            print(f"✅ Found transcript in {lang}")
            return transcript_text
        except Exception as e:
            print(f"❌ Failed {lang}: {str(e)}")
            continue
    
    # Method 2: Try any available language
    try:
        print("🔍 Trying any available language...")
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        
        # Get the first available transcript
        for transcript in transcript_list:
            try:
                transcript_data = transcript.fetch()
                transcript_text = " ".join([entry['text'] for entry in transcript_data])
                print(f"✅ Found transcript in language: {transcript.language}")
                return transcript_text
            except:
                continue
                
    except Exception as e:
        print(f"❌ No transcripts available: {str(e)}")
    
    # Method 3: Try to get auto-generated captions
    try:
        print("🔍 Trying auto-generated captions...")
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        transcript_text = " ".join([entry['text'] for entry in transcript_list])
        print("✅ Found auto-generated captions")
        return transcript_text
    except Exception as e:
        print(f"❌ Auto-generated captions failed: {str(e)}")
    
    return None

def get_video_metadata(url):
    """Get video metadata using yt-dlp"""
    try:
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'no_warnings': True,
            'extract_flat': False
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Check if video has captions
            has_captions = bool(info.get('automatic_captions') or info.get('subtitles'))
            
            return {
                'title': info.get('title', 'Unknown Title'),
                'description': info.get('description', ''),
                'duration': info.get('duration', 0),
                'has_captions': has_captions,
                'uploader': info.get('uploader', 'Unknown')
            }
    except Exception as e:
        print(f"Error getting video metadata: {e}")
        return None

def create_summary_from_description(description, title):
    """Create summary from video description if transcript unavailable"""
    if not description or len(description) < 100:
        return f"Summary unavailable. Video title: '{title}'. No transcript or description available for this video."
    
    # Use description for summary
    try:
        # Limit description to reasonable length
        desc_text = description[:2000] if len(description) > 2000 else description
        
        result = summarizer(
            desc_text, 
            max_length=150, 
            min_length=30, 
            do_sample=False
        )
        
        summary = result[0]['summary_text']
        return f"Summary from description: {summary}"
        
    except Exception as e:
        return f"Unable to generate summary. Video: '{title}'. Error: {str(e)}"

def chunk_text(text, max_chunk_size=1000):
    """Split text into chunks for processing"""
    words = text.split()
    chunks = []
    current_chunk = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) > max_chunk_size:
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk = [word]
                current_length = len(word)
        else:
            current_chunk.append(word)
            current_length += len(word) + 1
    
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    return chunks

def summarize_text(text):
    """Summarize text using transformer model"""
    if not text or len(text.strip()) < 50:
        return "Transcript too short to summarize or unavailable."
    
    try:
        # Chunk text if it's too long
        chunks = chunk_text(text, 1000)
        summaries = []
        
        for chunk in chunks:
            if len(chunk.strip()) > 50:
                result = summarizer(
                    chunk, 
                    max_length=150, 
                    min_length=30, 
                    do_sample=False
                )
                summaries.append(result[0]['summary_text'])
        
        # Combine summaries
        final_summary = " ".join(summaries)
        
        # If combined summary is too long, summarize again
        if len(final_summary) > 500:
            result = summarizer(
                final_summary, 
                max_length=200, 
                min_length=50, 
                do_sample=False
            )
            return result[0]['summary_text']
        
        return final_summary
        
    except Exception as e:
        print(f"Error in summarization: {e}")
        return "Error occurred while summarizing the video."

# Main function to get transcript with fallback
def get_transcript(video_id, url=None):
    """Main function to get transcript with multiple fallback methods"""
    
    # Try to get transcript
    transcript = get_transcript_multiple_methods(video_id)
    
    if transcript:
        return transcript
    
    # Fallback: Try to use video description
    if url:
        print("🔄 Transcript not available, trying video description...")
        metadata = get_video_metadata(url)
        
        if metadata and metadata.get('description'):
            print("✅ Using video description for summary")
            return f"DESCRIPTION_SUMMARY: {metadata['description']}"
    
    return None

# Updated summarize function
def summarize_video_content(video_id, url):
    """Complete video summarization with fallbacks"""
    
    # Get video metadata first
    metadata = get_video_metadata(url)
    title = metadata['title'] if metadata else "Unknown Video"
    
    # Try to get transcript
    content = get_transcript(video_id, url)
    
    if not content:
        return {
            'title': title,
            'summary': f"Sorry, this video doesn't have captions or transcripts available. Video title: '{title}'. Try another video with captions enabled.",
            'method': 'no_content'
        }
    
    # Check if we're using description
    if content.startswith("DESCRIPTION_SUMMARY:"):
        description = content.replace("DESCRIPTION_SUMMARY: ", "")
        summary = create_summary_from_description(description, title)
        return {
            'title': title,
            'summary': summary,
            'method': 'description'
        }
    
    # Normal transcript summarization
    summary = summarize_text(content)
    return {
        'title': title,
        'summary': summary,
        'method': 'transcript'
    }