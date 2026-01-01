import React, { useEffect, useState } from 'react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { CheckCircle, XCircle, Loader, TrendingUp, Mail } from 'lucide-react';
import { toast } from 'sonner';
import { useAuth } from '../context/AuthContext';

const VerifyEmail = () => {
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState('verifying'); // verifying, success, error
  const [errorMessage, setErrorMessage] = useState('');
  const { refreshUser } = useAuth();
  const navigate = useNavigate();
  const token = searchParams.get('token');

  useEffect(() => {
    const verifyEmail = async () => {
      if (!token) {
        setStatus('error');
        setErrorMessage('No verification token provided');
        return;
      }

      try {
        const response = await fetch(
          `${process.env.REACT_APP_BACKEND_URL}/api/auth/verify-email?token=${token}`,
          { method: 'POST' }
        );

        if (response.ok) {
          setStatus('success');
          await refreshUser();
          toast.success('Email verified successfully!');
        } else {
          const error = await response.json();
          setStatus('error');
          setErrorMessage(error.detail || 'Verification failed');
        }
      } catch (error) {
        setStatus('error');
        setErrorMessage('Failed to verify email. Please try again.');
      }
    };

    verifyEmail();
  }, [token, refreshUser]);

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <div className="bg-white border-2 border-slate-200 p-8 w-full max-w-md shadow-lg text-center">
        {/* Logo */}
        <Link to="/" className="inline-flex items-center gap-2 mb-8">
          <div className="w-12 h-12 bg-blue-900 flex items-center justify-center">
            <TrendingUp className="w-6 h-6 text-white" />
          </div>
          <span className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">
            0ption23
          </span>
        </Link>

        {status === 'verifying' && (
          <>
            <Loader className="w-16 h-16 text-blue-600 mx-auto mb-4 animate-spin" />
            <h1 className="text-2xl font-black text-slate-900 mb-2">Verifying Email</h1>
            <p className="text-slate-500">Please wait...</p>
          </>
        )}

        {status === 'success' && (
          <>
            <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <CheckCircle className="w-12 h-12 text-green-600" />
            </div>
            <h1 className="text-2xl font-black text-slate-900 mb-2">Email Verified!</h1>
            <p className="text-slate-500 mb-6">Your email has been verified successfully.</p>
            <button
              onClick={() => navigate('/subscribe')}
              className="w-full bg-blue-900 hover:bg-blue-800 text-white font-bold py-3 px-6 transition-colors"
            >
              Continue to Subscribe
            </button>
          </>
        )}

        {status === 'error' && (
          <>
            <div className="w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <XCircle className="w-12 h-12 text-red-600" />
            </div>
            <h1 className="text-2xl font-black text-slate-900 mb-2">Verification Failed</h1>
            <p className="text-slate-500 mb-6">{errorMessage}</p>
            <Link
              to="/login"
              className="block w-full bg-blue-900 hover:bg-blue-800 text-white font-bold py-3 px-6 transition-colors text-center"
            >
              Back to Login
            </Link>
          </>
        )}
      </div>
    </div>
  );
};

export default VerifyEmail;
