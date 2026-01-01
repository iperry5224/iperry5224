import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Mail, TrendingUp, ArrowLeft } from 'lucide-react';
import { toast } from 'sonner';

const ForgotPassword = () => {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [mockResetLink, setMockResetLink] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/auth/forgot-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email })
      });

      const data = await response.json();
      
      setSubmitted(true);
      toast.success('If an account exists, a reset link has been sent.');
      
      // In mock mode, show the reset link
      if (data.mock_reset_link) {
        setMockResetLink(data.mock_reset_link);
      }
    } catch (error) {
      toast.error('Failed to send reset email. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <div className="bg-white border-2 border-slate-200 p-8 w-full max-w-md shadow-lg">
        {/* Logo */}
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2">
            <div className="w-12 h-12 bg-blue-900 flex items-center justify-center">
              <TrendingUp className="w-6 h-6 text-white" />
            </div>
            <span className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">
              0ption23
            </span>
          </Link>
          <p className="text-sm font-mono text-slate-500 mt-2">Reset your password</p>
        </div>

        {!submitted ? (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-bold text-slate-700 mb-2">Email Address</label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  className="w-full pl-10 pr-4 py-3 border border-slate-200 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
                  required
                />
              </div>
              <p className="text-xs text-slate-400 mt-2">
                We'll send you a link to reset your password.
              </p>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-900 hover:bg-blue-800 disabled:bg-slate-300 text-white font-bold py-3 px-6 transition-colors"
            >
              {loading ? 'Sending...' : 'Send Reset Link'}
            </button>
          </form>
        ) : (
          <div className="text-center">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <Mail className="w-8 h-8 text-green-600" />
            </div>
            <h2 className="text-xl font-bold text-slate-900 mb-2">Check Your Email</h2>
            <p className="text-slate-500 mb-4">
              If an account exists for {email}, you'll receive a password reset link.
            </p>
            
            {/* Mock mode: Show reset link for testing */}
            {mockResetLink && (
              <div className="bg-yellow-50 border border-yellow-200 p-4 mb-4 text-left">
                <p className="text-xs font-bold text-yellow-800 mb-2">🧪 TEST MODE - Reset Link:</p>
                <Link 
                  to={mockResetLink}
                  className="text-sm text-blue-600 hover:text-blue-800 break-all underline"
                >
                  Click here to reset password
                </Link>
              </div>
            )}

            <button
              onClick={() => {
                setSubmitted(false);
                setEmail('');
                setMockResetLink('');
              }}
              className="text-blue-600 hover:text-blue-800 font-bold"
            >
              Try another email
            </button>
          </div>
        )}

        {/* Back to login */}
        <div className="mt-6 text-center">
          <Link to="/login" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700">
            <ArrowLeft className="w-4 h-4" />
            Back to login
          </Link>
        </div>
      </div>
    </div>
  );
};

export default ForgotPassword;
