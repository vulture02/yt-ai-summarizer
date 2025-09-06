# app.py - Updated with Gemini integration information
from flask import Flask, request, jsonify
from flask_cors import CORS
from summarizer import get_video_id_from_url, summarize_video_content
from database import init_db, save_summary, get_summaries, delete_summary

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()

@app.route('/api/summarize', methods=['POST'])
def summarize_video():
    """Summarize a YouTube video with Gemini API fallback"""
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
        
        # Use updated summarization function with Gemini fallback
        result = summarize_video_content(video_id, url)
        
        title = result['title']
        summary = result['summary']
        method = result['method']
        ai_provider = result.get('ai_provider', 'local')
        
        print(f"✅ Summary generated using: {method} ({ai_provider})")
        
        # Save to database
        summary_id = save_summary(uid, url, title, summary)
        
        # Return enhanced response with AI provider info
        response = {
            'id': summary_id,
            'title': title,
            'summary': summary,
            'success': True,
            'method': method,
            'ai_provider': ai_provider
        }
        
        # Add helpful message based on method and AI provider used
        if 'gemini' in method:
            if ai_provider == 'gemini':
                response['message'] = "Summary created using Google Gemini AI (advanced language model)."
            else:
                response['message'] = "Summary created using local AI with Gemini API fallback."
        elif 'transcript' in method:
            response['message'] = "Detailed summary created from video transcript using local AI models."
        elif 'description' in method:
            response['message'] = "Summary created from video description content."
        else:
            response['message'] = "Summary generated with available content."
        
        return jsonify(response)
        
    except Exception as e:
        print(f"❌ Error in summarize_video: {str(e)}")
        return jsonify({
            'error': f'Failed to process video: {str(e)}',
            'suggestion': 'Try a different video or check your internet connection'
        }), 500

@app.route('/api/history/<uid>', methods=['GET'])
def get_history(uid):
    """Get user's summarization history"""
    try:
        summaries = get_summaries(uid)
        results = []
        
        for row in summaries:
            results.append({
                'id': row[0],
                'url': row[1],
                'title': row[2],
                'summary': row[3],
                'created_at': row[4]
            })
        
        return jsonify(results)
        
    except Exception as e:
        print(f"❌ Error in get_history: {str(e)}")
        return jsonify({'error': 'Could not fetch history'}), 500

@app.route('/api/delete/<int:summary_id>', methods=['DELETE'])
def delete_summary_endpoint(summary_id):
    """Delete a specific summary"""
    try:
        data = request.json
        uid = data.get('uid')
        
        if not uid:
            return jsonify({'error': 'User ID required'}), 400
        
        success = delete_summary(summary_id, uid)
        
        if success:
            return jsonify({'success': True, 'message': 'Summary deleted successfully'})
        else:
            return jsonify({'error': 'Summary not found or access denied'}), 404
            
    except Exception as e:
        print(f"❌ Error in delete_summary: {str(e)}")
        return jsonify({'error': 'Could not delete summary'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint with Gemini integration status"""
    
    # Test Gemini API availability safely
    gemini_status = "not_configured"
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    
    if gemini_api_key:
        try:
            import requests
            gemini_url = "https://generativelanguage.googleapis.com/v1beta/models"
            gemini_test = requests.get(f"{gemini_url}?key={gemini_api_key}", timeout=5)
            gemini_status = "available" if gemini_test.status_code == 200 else "limited"
        except:
            gemini_status = "unavailable"
    
    return jsonify({
        'status': 'healthy',
        'message': 'AI YouTube Summarizer API with Gemini Integration',
        'ai_providers': {
            'local_models': 'BART/T5 available',
            'gemini_api': gemini_status
        },
        'endpoints': ['/api/summarize', '/api/history/<uid>', '/api/delete/<id>'],
        'features': [
            'Local AI summarization',
            'Gemini API fallback',
            'Comprehensive transcript analysis',
            'Multi-language support'
        ]
    })

@app.route('/api/test-video', methods=['POST'])
def test_video():
    """Test endpoint to check video content availability"""
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL required'}), 400
            
        video_id = get_video_id_from_url(url)
        if not video_id:
            return jsonify({'error': 'Invalid YouTube URL'}), 400
            
        print(f"🧪 Testing video: {video_id}")
        
        from summarizer import get_video_metadata_enhanced, get_transcript_robust
        
        # Test metadata
        metadata = None
        try:
            metadata = get_video_metadata_enhanced(url)
            print(f"📊 Metadata: {metadata['title'] if metadata else 'None'}")
        except Exception as e:
            print(f"❌ Metadata error: {e}")
        
        # Test transcript
        transcript = None
        try:
            transcript = get_transcript_robust(video_id)
            print(f"📝 Transcript: {len(transcript) if transcript else 0} chars")
        except Exception as e:
            print(f"❌ Transcript error: {e}")
        
        return jsonify({
            'video_id': video_id,
            'title': metadata['title'] if metadata else 'Unknown',
            'has_transcript': bool(transcript),
            'transcript_length': len(transcript) if transcript else 0,
            'has_description': bool(metadata and metadata.get('description')),
            'description_length': len(metadata.get('description', '')) if metadata else 0,
            'can_summarize_locally': bool(transcript or (metadata and len(metadata.get('description', '')) > 300)),
            'gemini_fallback_available': True,
            'summary_method_priority': [
                'Local AI with transcript',
                'Local AI with description', 
                'Gemini API with available content',
                'Gemini API with title-based generation'
            ]
        })
        
    except Exception as e:
        print(f"❌ Test video error: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Flask server with Gemini API integration...")
    print("📝 Database initialized")
    print("🤖 AI models ready:")
    print("   • Local: BART/T5 for fast processing")
    print("   • Cloud: Gemini API for advanced summarization")
    print("🔧 Available endpoints:")
    print("   GET  /api/health - Health check with AI status")
    print("   POST /api/summarize - Summarize with Gemini fallback")  
    print("   GET  /api/history/<uid> - Get user history")
    print("   POST /api/test-video - Test video content availability")
    print("   DELETE /api/delete/<id> - Delete summary")
    print("")
    print("✨ Features:")
    print("   • Comprehensive transcript analysis")
    print("   • Intelligent AI provider selection")
    print("   • Gemini API fallback for maximum reliability")
    print("   • Enhanced educational content structuring")
    print("")
    app.run(debug=True, host='0.0.0.0', port=5000)