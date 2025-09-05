# app.py - Updated with better error handling
from flask import Flask, request, jsonify
from flask_cors import CORS
from summarizer import get_video_id_from_url, summarize_video_content
from database import init_db, save_summary, get_summaries

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Initialize database
init_db()

@app.route('/api/summarize', methods=['POST'])
def summarize_video():
    """Summarize a YouTube video with better error handling"""
    try:
        data = request.json
        url = data.get('url')
        uid = data.get('uid')
        
        if not url or not uid:
            return jsonify({'error': 'Missing URL or user ID'}), 400
        
        print(f"🎥 Processing video: {url}")
        
        # Extract video ID
        video_id = get_video_id_from_url(url)
        if not video_id:
            return jsonify({'error': 'Invalid YouTube URL format'}), 400
        
        print(f"📋 Video ID extracted: {video_id}")
        
        # Use updated summarization function
        result = summarize_video_content(video_id, url)
        
        title = result['title']
        summary = result['summary']
        method = result['method']
        
        print(f"✅ Summary generated using: {method}")
        
        # Save to database
        save_summary(uid, url, title, summary)
        
        # Return response with additional info
        response = {
            'title': title,
            'summary': summary,
            'success': True,
            'method': method
        }
        
        # Add helpful message based on method used
        if method == 'no_content':
            response['message'] = "This video doesn't have captions. Try videos with CC (closed captions)."
        elif method == 'description':
            response['message'] = "Transcript unavailable, summary created from video description."
        else:
            response['message'] = "Summary created from video transcript."
        
        return jsonify(response)
        
    except Exception as e:
        print(f"❌ Error in summarize_video: {str(e)}")
        return jsonify({
            'error': f'Failed to process video: {str(e)}',
            'suggestion': 'Try a different video with captions enabled'
        }), 500

@app.route('/api/history/<uid>', methods=['GET'])
def get_history(uid):
    """Get user's summarization history"""
    try:
        summaries = get_summaries(uid)
        results = []
        
        for row in summaries:
            results.append({
                'url': row[0],
                'title': row[1],
                'summary': row[2],
                'created_at': row[3]
            })
        
        return jsonify(results)
        
    except Exception as e:
        print(f"❌ Error in get_history: {str(e)}")
        return jsonify({'error': 'Could not fetch history'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'AI YouTube Summarizer API is running',
        'endpoints': ['/api/summarize', '/api/history/<uid>']
    })

@app.route('/api/test-video', methods=['POST'])
def test_video():
    """Test endpoint to check if a video has captions"""
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL required'}), 400
            
        video_id = get_video_id_from_url(url)
        if not video_id:
            return jsonify({'error': 'Invalid YouTube URL'}), 400
            
        print(f"🧪 Testing video: {video_id}")
        
        # Import the functions from summarizer  
        from summarizer import get_video_metadata, get_transcript_multiple_methods
        
        # Test metadata
        metadata = None
        try:
            metadata = get_video_metadata(url)
            print(f"📊 Metadata retrieved: {metadata['title'] if metadata else 'None'}")
        except Exception as e:
            print(f"❌ Metadata error: {e}")
        
        # Test transcript
        transcript = None
        try:
            transcript = get_transcript_multiple_methods(video_id)
            print(f"📝 Transcript length: {len(transcript) if transcript else 0}")
        except Exception as e:
            print(f"❌ Transcript error: {e}")
        
        return jsonify({
            'video_id': video_id,
            'title': metadata['title'] if metadata else 'Unknown',
            'has_captions': bool(transcript),
            'transcript_length': len(transcript) if transcript else 0,
            'has_description': bool(metadata and metadata.get('description')),
            'description_length': len(metadata.get('description', '')) if metadata else 0,
            'can_summarize': bool(transcript or (metadata and metadata.get('description')))
        })
        
    except Exception as e:
        print(f"❌ Test video error: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Flask server...")
    print("📝 Database initialized")
    print("🤖 AI model ready")
    print("📋 Available endpoints:")
    print("   GET  /api/health - Health check")
    print("   POST /api/summarize - Summarize video")  
    print("   GET  /api/history/<uid> - Get user history")
    print("   POST /api/test-video - Test if video has captions")
    print("")
    print("💡 Tips:")
    print("   - Use videos with CC (closed captions)")
    print("   - Educational/news videos usually have captions")
    print("   - Avoid music videos (rarely have captions)")
    print("")
    app.run(debug=True, host='0.0.0.0', port=5000)