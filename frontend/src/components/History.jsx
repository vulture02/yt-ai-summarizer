import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getUserHistory, deleteSummary } from '../services/api';
import { signOut } from 'firebase/auth';
import { auth } from '../firebase';
import toast from 'react-hot-toast';
import LoadingSpinner from './LoadingSpinner';
import { Cross } from 'lucide-react';

const History = ({ user }) => {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchHistory();
  }, [user]);

  const fetchHistory = async () => {
    try {
      const data = await getUserHistory(user.uid);
      setHistory(data);
    } catch (error) {
      setError(error.error || 'Failed to load history');
      toast.error('Failed to load history');
    }
    setLoading(false);
  };

  const handleLogout = async () => {
    try {
      await signOut(auth);
      toast.success('Logged out successfully');
    } catch (error) {
      toast.error('Error logging out');
    }
  };

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true // 12hr format (AM/PM)
  });
};

  const openVideo = (url) => {
    window.open(url, '_blank');
    toast.success('Opening video...');
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    toast.success('Summary copied!');
  };

  const handleDeleteSummary = async (summaryId) => {
  const confirmDelete = window.confirm(
    'Are you sure you want to delete this summary? This action cannot be undone.'
  );
  if (!confirmDelete) return;

  try {
    await deleteSummary(summaryId, user.uid);
    toast.success('✅ Summary deleted successfully!', { duration: 4000 });
    fetchHistory();
  } catch (error) {
    console.error(error);
    toast.error(error.error || '❌ Failed to delete summary', { duration: 4000 });
  }
};


  const getDisplayName = () => {
    return user.displayName || user.email?.split('@')[0] || 'User';
  };

  const getProfilePicture = () => {
    return user.photoURL || `https://ui-avatars.com/api/?name=${encodeURIComponent(getDisplayName())}&background=3b82f6&color=fff&size=40`;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 flex items-center justify-center">
        <div className="card">
          <LoadingSpinner size="lg" text="Loading your history..." />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-md border-b border-white/20 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <h1 className="text-2xl font-bold text-gray-900">
                Your Summary History
              </h1>
            </div>
            
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-3">
                <img
                  src={getProfilePicture()}
                  alt="Profile"
                  className="w-8 h-8 rounded-full border-2 border-blue-200"
                />
                <span className="hidden sm:block text-gray-700 font-medium">
                  {getDisplayName()}
                </span>
              </div>
              
              <button
                onClick={() => navigate('/dashboard')}
                className="btn-secondary text-sm"
              >
                Dashboard
              </button>
              
              <button
                onClick={handleLogout}
                className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto px-4 py-8">
        {error && (
          <div className="card bg-red-50 border-red-200 mb-6">
            <div className="flex items-center space-x-2 text-red-700">
              <span><Cross/></span>
              <p>{error}</p>
            </div>
          </div>
        )}

        {history.length === 0 ? (
          <div className="card text-center">
            <div className="py-12">
              <div className="text-6xl mb-4">📭</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                No summaries yet!
              </h3>
              <p className="text-gray-600 mb-6">
                Start by summarizing your first YouTube video to see it here.
              </p>
              <button
                onClick={() => navigate('/dashboard')}
                className="btn-primary"
              >
                ✨ Create Your First Summary
              </button>
            </div>
          </div>
        ) : (
          <>
            {/* Stats */}
            <div className="card mb-8 bg-gradient-to-r from-blue-600 to-purple-600 text-white">
              <div className="text-center">
                <h2 className="text-2xl font-bold mb-2">
                  {history.length} Video{history.length !== 1 ? 's' : ''} Summarized
                </h2>
                <p className="opacity-90">
                  Keep exploring and learning with AI-powered summaries! 🚀
                </p>
              </div>
            </div>

            {/* History List */}
            <div className="space-y-6">
              {history.map((item, index) => (
                <div key={index} className="card hover:shadow-xl transition-shadow duration-300">
                  <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-start justify-between mb-3">
                        <h3 className="text-lg font-semibold text-gray-900 pr-4">
                          {item.title}
                        </h3>
                        <div className="flex items-center space-x-2 flex-shrink-0">
                          <button
                            onClick={() => openVideo(item.url)}
                            className="bg-red-600 hover:bg-red-700 text-white px-3 py-1 rounded-lg text-sm font-medium transition-colors"
                            title="Watch on YouTube"
                          >
                            Watch
                          </button>
                          <button
                            onClick={() => copyToClipboard(item.summary)}
                            className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded-lg text-sm font-medium transition-colors"
                            title="Copy summary"
                          >
                            Copy
                          </button>
                          <button
                            onClick={() => handleDeleteSummary(item.id)}
                            className="bg-red-500 hover:bg-red-600 text-white px-3 py-1 rounded-lg text-sm font-medium transition-colors"
                            title="Delete summary"
                          >
                            Delete
                          </button>
                        </div>
                      </div>
                      
                      {/* 🔥 Updated Summary Section */}
                      <div className="bg-gray-50 rounded-lg p-4 border-l-4 border-blue-500">
                        <ul className="list-disc list-inside space-y-2 text-gray-700 leading-relaxed">
                          {item.summary
                            .split(/[.\n]/)
                            .map((point, idx) =>
                              point.trim() ? (
                                <li key={idx}>
                                  <span className="font-semibold">{point.trim()}</span>
                                </li>
                              ) : null
                            )}
                        </ul>
                      </div>
                      
                      <div className="flex items-center justify-between mt-3 text-sm text-gray-500">
                        <span className="flex items-center space-x-1">
                          <span>{formatDate(item.created_at)}</span>
                        </span>
                        <span className="flex items-center space-x-1">
                          <span className="truncate max-w-xs">
                            {item.url}
                          </span>
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Load More Button (Future Enhancement) */}
            {history.length >= 10 && (
              <div className="text-center mt-8">
                <button className="btn-secondary">
                  Load More Summaries
                </button>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
};

export default History;
