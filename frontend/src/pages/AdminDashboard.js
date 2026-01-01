import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { MessageSquare, Trash2, CheckCircle, Clock, ArrowLeft, RefreshCw, Lock, Eye, EyeOff } from 'lucide-react';
import { toast } from 'sonner';

const ADMIN_PASSWORD = 'W1nn1ng1n2026!';

const AdminDashboard = () => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [passwordInput, setPasswordInput] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [authError, setAuthError] = useState('');
  
  const [feedback, setFeedback] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  // Check if already authenticated on mount
  useEffect(() => {
    const authStatus = sessionStorage.getItem('adminAuthenticated');
    if (authStatus === 'true') {
      setIsAuthenticated(true);
    }
  }, []);

  const handleLogin = (e) => {
    e.preventDefault();
    if (passwordInput === ADMIN_PASSWORD) {
      setIsAuthenticated(true);
      sessionStorage.setItem('adminAuthenticated', 'true');
      setAuthError('');
      toast.success('Welcome, Admin!');
    } else {
      setAuthError('Incorrect password');
      setPasswordInput('');
    }
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    sessionStorage.removeItem('adminAuthenticated');
    toast.success('Logged out successfully');
  };

  const fetchFeedback = async () => {
    setLoading(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/feedback`);
      const data = await response.json();
      setFeedback(data.feedback || []);
    } catch (error) {
      toast.error('Failed to load feedback');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isAuthenticated) {
      fetchFeedback();
    }
  }, [isAuthenticated]);

  const updateFeedbackStatus = async (index, newStatus) => {
    try {
      const item = feedback[index];
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/feedback/${encodeURIComponent(item.submitted_at)}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus })
      });
      
      if (response.ok) {
        const updatedFeedback = [...feedback];
        updatedFeedback[index] = { ...item, status: newStatus };
        setFeedback(updatedFeedback);
        toast.success(`Marked as ${newStatus}`);
      }
    } catch (error) {
      toast.error('Failed to update status');
    }
  };

  const deleteFeedback = async (index) => {
    try {
      const item = feedback[index];
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/feedback/${encodeURIComponent(item.submitted_at)}`, {
        method: 'DELETE'
      });
      
      if (response.ok) {
        const updatedFeedback = feedback.filter((_, i) => i !== index);
        setFeedback(updatedFeedback);
        toast.success('Feedback deleted');
      }
    } catch (error) {
      toast.error('Failed to delete feedback');
    }
  };

  const filteredFeedback = feedback.filter(item => {
    if (filter === 'all') return true;
    return item.status === filter;
  });

  const getStatusBadge = (status) => {
    switch (status) {
      case 'new':
        return <span className="px-2 py-1 text-xs font-bold bg-blue-100 text-blue-700 uppercase">New</span>;
      case 'reviewed':
        return <span className="px-2 py-1 text-xs font-bold bg-yellow-100 text-yellow-700 uppercase">Reviewed</span>;
      case 'resolved':
        return <span className="px-2 py-1 text-xs font-bold bg-green-100 text-green-700 uppercase">Resolved</span>;
      default:
        return <span className="px-2 py-1 text-xs font-bold bg-slate-100 text-slate-700 uppercase">{status}</span>;
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  // Login screen
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="bg-white border-2 border-slate-200 p-8 w-full max-w-md shadow-lg">
          <div className="text-center mb-8">
            <div className="w-16 h-16 bg-blue-900 flex items-center justify-center mx-auto mb-4">
              <Lock className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">
              Admin Access
            </h1>
            <p className="text-sm font-mono text-slate-500 mt-1">Enter password to continue</p>
          </div>
          
          <form onSubmit={handleLogin}>
            <div className="mb-4">
              <label className="block text-sm font-bold text-slate-700 mb-2">Password</label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={passwordInput}
                  onChange={(e) => setPasswordInput(e.target.value)}
                  placeholder="Enter admin password"
                  className="w-full p-3 pr-10 border border-slate-200 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
                  autoFocus
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                </button>
              </div>
              {authError && (
                <p className="text-red-500 text-sm mt-2">{authError}</p>
              )}
            </div>
            
            <button
              type="submit"
              className="w-full bg-blue-900 hover:bg-blue-800 text-white font-bold py-3 px-6 transition-colors"
            >
              Access Dashboard
            </button>
          </form>
          
          <div className="mt-6 text-center">
            <Link to="/dashboard" className="text-sm text-slate-500 hover:text-blue-600 transition-colors">
              ← Back to Dashboard
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <div className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link to="/dashboard" className="text-slate-500 hover:text-slate-900 transition-colors">
                <ArrowLeft className="w-5 h-5" />
              </Link>
              <div>
                <h1 className="text-3xl font-black font-primary uppercase tracking-tight text-slate-900">
                  Admin Dashboard
                </h1>
                <p className="text-sm font-mono text-slate-500">Manage user feedback</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={fetchFeedback}
                className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold transition-colors"
              >
                <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                Refresh
              </button>
              <button
                onClick={handleLogout}
                className="flex items-center gap-2 px-4 py-2 bg-red-100 hover:bg-red-200 text-red-700 font-bold transition-colors"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-6 py-8">
        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white border border-slate-200 p-6">
            <p className="text-xs font-mono uppercase text-slate-500 mb-1">Total Feedback</p>
            <p className="text-3xl font-bold text-slate-900">{feedback.length}</p>
          </div>
          <div className="bg-white border border-blue-200 p-6 border-l-4 border-l-blue-500">
            <p className="text-xs font-mono uppercase text-slate-500 mb-1">New</p>
            <p className="text-3xl font-bold text-blue-600">{feedback.filter(f => f.status === 'new').length}</p>
          </div>
          <div className="bg-white border border-yellow-200 p-6 border-l-4 border-l-yellow-500">
            <p className="text-xs font-mono uppercase text-slate-500 mb-1">Reviewed</p>
            <p className="text-3xl font-bold text-yellow-600">{feedback.filter(f => f.status === 'reviewed').length}</p>
          </div>
          <div className="bg-white border border-green-200 p-6 border-l-4 border-l-green-500">
            <p className="text-xs font-mono uppercase text-slate-500 mb-1">Resolved</p>
            <p className="text-3xl font-bold text-green-600">{feedback.filter(f => f.status === 'resolved').length}</p>
          </div>
        </div>

        {/* Filter Tabs */}
        <div className="flex gap-2 mb-6">
          {['all', 'new', 'reviewed', 'resolved'].map((status) => (
            <button
              key={status}
              onClick={() => setFilter(status)}
              className={`px-4 py-2 font-bold text-sm uppercase transition-colors ${
                filter === status
                  ? 'bg-blue-900 text-white'
                  : 'bg-white border border-slate-200 text-slate-600 hover:bg-slate-50'
              }`}
            >
              {status}
            </button>
          ))}
        </div>

        {/* Feedback List */}
        <div className="bg-white border border-slate-200">
          <div className="border-b border-slate-200 p-6">
            <h2 className="text-xl font-black font-primary uppercase tracking-tight text-slate-900 flex items-center gap-2">
              <MessageSquare className="w-5 h-5" />
              Feedback ({filteredFeedback.length})
            </h2>
          </div>

          {loading ? (
            <div className="p-12 text-center">
              <div className="animate-spin text-4xl mb-4">⏳</div>
              <p className="text-slate-500 font-mono">Loading feedback...</p>
            </div>
          ) : filteredFeedback.length === 0 ? (
            <div className="p-12 text-center">
              <MessageSquare className="w-12 h-12 text-slate-300 mx-auto mb-4" />
              <p className="text-slate-500 font-mono">No feedback found</p>
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {filteredFeedback.map((item, index) => (
                <div key={index} className="p-6 hover:bg-slate-50 transition-colors">
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-3 mb-3">
                        {getStatusBadge(item.status)}
                        <span className="text-xs text-slate-400 font-mono flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {formatDate(item.submitted_at)}
                        </span>
                      </div>
                      <p className="text-slate-900 leading-relaxed">{item.message}</p>
                      {item.email && (
                        <p className="text-sm text-slate-500 mt-2">
                          From: <a href={`mailto:${item.email}`} className="text-blue-600 hover:underline">{item.email}</a>
                        </p>
                      )}
                    </div>
                    <div className="flex items-center gap-2">
                      {item.status === 'new' && (
                        <button
                          onClick={() => updateFeedbackStatus(index, 'reviewed')}
                          className="p-2 text-yellow-600 hover:bg-yellow-50 transition-colors"
                          title="Mark as Reviewed"
                        >
                          <CheckCircle className="w-5 h-5" />
                        </button>
                      )}
                      {item.status === 'reviewed' && (
                        <button
                          onClick={() => updateFeedbackStatus(index, 'resolved')}
                          className="p-2 text-green-600 hover:bg-green-50 transition-colors"
                          title="Mark as Resolved"
                        >
                          <CheckCircle className="w-5 h-5" />
                        </button>
                      )}
                      <button
                        onClick={() => deleteFeedback(index)}
                        className="p-2 text-red-500 hover:bg-red-50 transition-colors"
                        title="Delete"
                      >
                        <Trash2 className="w-5 h-5" />
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
