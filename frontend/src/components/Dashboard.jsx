import React, { useState, useEffect } from 'react';
import { signOut } from 'firebase/auth';
import { auth } from '../firebase';
import { summarizeVideo, deleteSummary } from '../services/api';
import { useNavigate, useLocation } from 'react-router-dom';
import { Video, Copy, Trash2, History, LogOut, CheckCircle, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import LoadingSpinner from './LoadingSpinner';

const Dashboard = ({ user }) => {
  const [url, setUrl] = useState('');
  const [summary, setSummary] = useState(null);
  const [summaryId, setSummaryId] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  // Check if user came from login with a pending URL
  useEffect(() => {
    const pendingUrl = location.state?.url;
    if (pendingUrl) {
      setUrl(pendingUrl);
      toast.success('Welcome! Your video URL is ready to summarize');
    }
  }, [location.state]);

  const handleLogout = async () => {
    try {
      await signOut(auth);
      toast.success('Logged out successfully');
    } catch (error) {
      toast.error('Error logging out');
    }
  };

  const handleSummarize = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;

    setLoading(true);
    setSummary(null);
    setSummaryId(null);

    const loadingToast = toast.loading('Generating AI summary... 🤖');

    try {
      const result = await summarizeVideo(url, user.uid);
      setSummary(result);
      setSummaryId(result.id);
      setUrl('');
      toast.success('Summary generated successfully!', { id: loadingToast });
      
      // Show additional message based on method
      if (result.message) {
        setTimeout(() => toast(result.message), 1000);
      }
    } catch (error) {
      toast.error(error.error || 'Failed to summarize video', { id: loadingToast });
    }
    setLoading(false);
  };

  const isValidYouTubeUrl = (url) => {
    return url.includes('youtube.com/watch') || 
           url.includes('youtu.be/') || 
           url.includes('youtube.com/embed/');
  };

  const getDisplayName = () => {
    return user.displayName || user.email?.split('@')[0] || 'User';
  };

  const getProfilePicture = () => {
    return user.photoURL || `https://ui-avatars.com/api/?name=${encodeURIComponent(getDisplayName())}&background=3b82f6&color=fff&size=40`;
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    toast.success('Copied to clipboard!');
  };

const handleDeleteSummary = async () => {
  if (!summaryId) return;

  const confirmDelete = window.confirm(
    'Are you sure you want to delete this summary? This action cannot be undone.'
  );
  if (!confirmDelete) return;

  try {
    await deleteSummary(summaryId, user.uid);
    setSummary(null);
    setSummaryId(null);
    toast.success('✅ Summary deleted successfully!', { duration: 4000 });
  } catch (error) {
    console.error(error);
    toast.error(error.error || '❌ Failed to delete summary', { duration: 4000 });
  }
};


  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 overflow-hidden">
      {/* Animated Background */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-pulse"></div>
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-blue-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-pulse delay-1000"></div>
        <div className="absolute top-40 left-40 w-80 h-80 bg-pink-500 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-pulse delay-2000"></div>
      </div>

      {/* Header */}
      <header className="relative z-10 bg-white/10 backdrop-blur-md border-b border-white/20 sticky top-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-4">
              <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                <Video className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-white">
                  YouTube Video Summarizer
                </h1>
                <p className="text-purple-200 text-sm">Welcome back, {getDisplayName()}!</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-3 bg-white/10 backdrop-blur-sm rounded-xl px-4 py-2 border border-white/20">
                <img
                  src={getProfilePicture()}
                  alt="Profile"
                  className="w-8 h-8 rounded-full border-2 border-white/30"
                />
                <span className="hidden sm:block text-white font-medium">
                  {getDisplayName()}
                </span>
              </div>
              
              <button
                onClick={() => navigate('/history')}
                className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white px-6 py-3 rounded-xl font-semibold transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl flex items-center space-x-2"
              >
                <History className="w-4 h-4" />
                <span>History</span>
              </button>
              
              <button
                onClick={handleLogout}
                className="bg-gradient-to-r from-red-600 to-pink-600 hover:from-red-700 hover:to-pink-700 text-white px-6 py-3 rounded-xl font-semibold transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl flex items-center space-x-2"
              >
                <LogOut className="w-4 h-4" />
                <span>Logout</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10 max-w-4xl mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="text-center mb-12">
          <div className="inline-flex items-center bg-white/10 backdrop-blur-sm rounded-full px-6 py-3 mb-8 border border-white/20">
            <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse mr-3"></span>
            <span className="text-white font-medium">Ready to Summarize</span>
          </div>
          
          <h2 className="text-5xl font-bold text-white mb-6">
            Welcome back, {getDisplayName()}!
          </h2>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto">
            Paste a YouTube URL below to get an AI-powered summary in seconds
          </p>
        </div>

        {/* URL Input Form */}
        <div className="bg-white/10 backdrop-blur-md rounded-2xl p-8 border border-white/20 shadow-2xl mb-8">
          <form onSubmit={handleSummarize}>
            <div className="flex flex-col sm:flex-row gap-4">
              <div className="flex-1">
                <div className="relative">
                  <input
                    type="url"
                    placeholder="https://www.youtube.com/watch?v=..."
                    value={url}
                    onChange={(e) => setUrl(e.target.value)}
                    className={`w-full px-6 py-4 bg-white/20 backdrop-blur-sm border-2 rounded-xl text-white placeholder-gray-300 focus:outline-none focus:ring-4 focus:ring-blue-500/50 transition-all duration-300 ${
                      url && !isValidYouTubeUrl(url) ? 'border-red-500 focus:ring-red-500/50' : 'border-white/30 focus:border-blue-400'
                    }`}
                    required
                  />
                  {url && isValidYouTubeUrl(url) && (
                    <div className="absolute right-4 top-1/2 transform -translate-y-1/2">
                      <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center animate-pulse">
                        <CheckCircle className="w-4 h-4 text-white" />
                      </div>
                    </div>
                  )}
                </div>
                {url && !isValidYouTubeUrl(url) && (
                  <p className="text-red-400 text-sm mt-2 flex items-center">
                    <AlertCircle className="w-4 h-4 mr-2" />
                    Please enter a valid YouTube URL
                  </p>
                )}
              </div>
              <button
                type="submit"
                disabled={loading || (url && !isValidYouTubeUrl(url))}
                className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-gray-600 disabled:to-gray-700 text-white px-8 py-4 rounded-xl font-bold text-lg transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl disabled:transform-none disabled:cursor-not-allowed whitespace-nowrap"
              >
                {loading ? (
                  <div className="flex items-center space-x-2">
                    <div className="w-5 h-5 animate-spin rounded-full border-2 border-white border-t-transparent"></div>
                    <span>Processing...</span>
                  </div>
                ) : (
                  <span className="flex items-center space-x-2">
                    <span>Get Summary</span>
                  </span>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Loading State */}
        {loading && (
          <div className="bg-white/10 backdrop-blur-md rounded-2xl p-12 border border-white/20 shadow-2xl text-center">
            <LoadingSpinner size="lg" text="AI is analyzing the video..." />
            <p className="text-gray-300 mt-6 text-lg">This may take a few moments</p>
            <div className="mt-6 flex justify-center">
              <div className="flex space-x-2">
                <div className="w-3 h-3 bg-blue-500 rounded-full animate-bounce"></div>
                <div className="w-3 h-3 bg-purple-500 rounded-full animate-bounce delay-100"></div>
                <div className="w-3 h-3 bg-pink-500 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}

        {/* Summary Result */}
        {/* Summary Result */}
{summary && (
  <div className="bg-white/10 backdrop-blur-md rounded-2xl p-8 border border-white/20 shadow-2xl animate-fadeIn">
    <div className="flex justify-between items-start mb-6">
      <div className="flex items-center space-x-3">
        <div className="w-12 h-12 bg-gradient-to-r from-green-500 to-blue-500 rounded-xl flex items-center justify-center">
          <span className="text-2xl">📄</span>
        </div>
        <div>
          <h3 className="text-2xl font-bold text-white">Video Summary</h3>
          <p className="text-gray-300 text-sm">Generated summary</p>
        </div>
      </div>
      <div className="flex space-x-3">
        <button
          onClick={() => copyToClipboard(summary.summary)}
          className="bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white p-3 rounded-xl transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl"
          title="Copy summary"
        >
          <Copy className="w-4 h-4" />
        </button>
        <button
          onClick={handleDeleteSummary}
          className="bg-gradient-to-r from-red-600 to-red-700 hover:from-red-700 hover:to-red-800 text-white p-3 rounded-xl transition-all duration-300 transform hover:scale-105 shadow-lg hover:shadow-xl"
          title="Delete summary"
        >
          <Trash2 className="w-4 h-4" />
        </button>
        <span className="bg-gradient-to-r from-green-500 to-blue-500 text-white px-4 py-2 rounded-xl text-sm font-medium shadow-lg">
          Generated
        </span>
      </div>
    </div>
    
    <div className="bg-white/10 backdrop-blur-sm rounded-xl p-8 border border-white/20 mb-6">
      <h4 className="font-bold text-white text-xl mb-4">
        {summary.title}
      </h4>

      {/* Convert summary into bullet points */}
      <ul className="list-disc list-inside space-y-3 text-gray-200 text-lg">
        {summary.summary
          .split(/[.\n]/) // split into points by sentence/line
          .map((point, index) =>
            point.trim() ? (
              <li key={index} className="leading-relaxed">
                <span className="font-bold">{point.trim()}</span>
              </li>
            ) : null
          )}
      </ul>
    </div>
    
    <div className="flex justify-between items-center">
      <span className="flex items-center space-x-2 text-green-400">
        <span className="w-3 h-3 bg-green-400 rounded-full animate-pulse"></span>
        <span className="font-medium">Saved to your history</span>
      </span>
      {summary.method && (
        <span className="bg-white/20 text-white px-3 py-1 rounded-lg text-sm font-medium">
          Method: {summary.method}
        </span>
      )}
    </div>
  </div>
)}


        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mt-16">
          <div className="group">
            <div className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:bg-white/20 transition-all duration-500 transform hover:scale-105 hover:-translate-y-2 text-center">
              <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 transition-transform duration-300 mx-auto">
                🧠
              </div>
              <h3 className="text-xl font-bold text-white mb-4">Smart Technology</h3>
              <p className="text-gray-300 leading-relaxed">
                All summaries are automatically saved to your personal history
              </p>
            </div>
          </div>
          
          <div className="group">
            <div className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:bg-white/20 transition-all duration-500 transform hover:scale-105 hover:-translate-y-2 text-center">
              <div className="w-16 h-16 bg-gradient-to-r from-green-500 to-teal-600 rounded-2xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 transition-transform duration-300 mx-auto">
                ⚡
              </div>
              <h3 className="text-xl font-bold text-white mb-4">Fast Processing</h3>
              <p className="text-gray-300 leading-relaxed">
                Get comprehensive summaries in seconds, even for long videos
              </p>
            </div>
          </div>

          <div className="group">
            <div className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:bg-white/20 transition-all duration-500 transform hover:scale-105 hover:-translate-y-2 text-center">
              <div className="w-16 h-16 bg-gradient-to-r from-orange-500 to-red-600 rounded-2xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 transition-transform duration-300 mx-auto">
                🎯
              </div>
              <h3 className="text-xl font-bold text-white mb-4">Key Insights</h3>
              <p className="text-gray-300 leading-relaxed">
                Extracts the most important information from any video
              </p>
            </div>
          </div>
        </div>

        {/* Tips Section */}
        <div className="bg-gradient-to-r from-blue-600/20 to-purple-600/20 backdrop-blur-sm rounded-2xl p-8 border border-white/20 mt-16">
          <div className="flex items-center space-x-3 mb-6">
            <div className="w-12 h-12 bg-gradient-to-r from-yellow-500 to-orange-500 rounded-xl flex items-center justify-center">
              <span className="text-2xl">💡</span>
            </div>
            <h3 className="text-2xl font-bold text-white">Tips</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center flex-shrink-0 mt-1">
                <span className="text-white text-sm font-bold">1</span>
              </div>
              <div>
                <h4 className="font-semibold text-white mb-2">Educational Content</h4>
                <p className="text-gray-300 text-sm">TED Talks, tutorials, and lectures work best</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-green-500 to-teal-600 rounded-lg flex items-center justify-center flex-shrink-0 mt-1">
                <span className="text-white text-sm font-bold">2</span>
              </div>
              <div>
                <h4 className="font-semibold text-white mb-2">Closed Captions</h4>
                <p className="text-gray-300 text-sm">Look for videos with CC for best results</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-orange-500 to-red-600 rounded-lg flex items-center justify-center flex-shrink-0 mt-1">
                <span className="text-white text-sm font-bold">3</span>
              </div>
              <div>
                <h4 className="font-semibold text-white mb-2">News & Documentaries</h4>
                <p className="text-gray-300 text-sm">Usually have excellent transcripts</p>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default Dashboard;