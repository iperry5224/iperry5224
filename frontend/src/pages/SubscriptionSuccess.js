import React, { useEffect, useState } from 'react';
import { Link, useSearchParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { CheckCircle, Loader } from 'lucide-react';
import { toast } from 'sonner';

const SubscriptionSuccess = () => {
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState('checking'); // checking, success, error
  const { token, refreshUser } = useAuth();
  const navigate = useNavigate();
  const sessionId = searchParams.get('session_id');

  useEffect(() => {
    const checkPaymentStatus = async () => {
      if (!sessionId || !token) {
        setStatus('error');
        return;
      }

      let attempts = 0;
      const maxAttempts = 10;
      const pollInterval = 2000;

      const poll = async () => {
        try {
          const response = await fetch(
            `${process.env.REACT_APP_BACKEND_URL}/api/subscription/status/${sessionId}`,
            {
              headers: { 'Authorization': `Bearer ${token}` }
            }
          );

          if (!response.ok) {
            throw new Error('Failed to check status');
          }

          const data = await response.json();

          if (data.payment_status === 'paid') {
            setStatus('success');
            await refreshUser();
            toast.success('Subscription activated!');
            return;
          }

          if (data.status === 'expired') {
            setStatus('error');
            toast.error('Payment session expired');
            return;
          }

          // Continue polling
          attempts++;
          if (attempts < maxAttempts) {
            setTimeout(poll, pollInterval);
          } else {
            setStatus('error');
          }
        } catch (error) {
          console.error('Error checking payment:', error);
          attempts++;
          if (attempts < maxAttempts) {
            setTimeout(poll, pollInterval);
          } else {
            setStatus('error');
          }
        }
      };

      poll();
    };

    checkPaymentStatus();
  }, [sessionId, token, refreshUser]);

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <div className="bg-white border-2 border-slate-200 p-8 w-full max-w-md shadow-lg text-center">
        {/* Logo */}
        <Link to="/" className="inline-block mb-8">
          <img 
            src="/option23_logo.png" 
            alt="0ption23 Logo" 
            className="h-20 mx-auto"
          />
        </Link>

        {status === 'checking' && (
          <>
            <Loader className="w-16 h-16 text-blue-600 mx-auto mb-4 animate-spin" />
            <h1 className="text-2xl font-black text-slate-900 mb-2">Processing Payment</h1>
            <p className="text-slate-500">Please wait while we confirm your payment...</p>
          </>
        )}

        {status === 'success' && (
          <>
            <div className="bg-blue-900 p-6 -mx-8 -mt-8 mb-6">
              <img 
                src="/white_option23_logo.png" 
                alt="0ption23 Logo" 
                className="h-24 mx-auto mb-4"
              />
              <div className="flex items-center justify-center gap-2 mb-2">
                <CheckCircle className="w-8 h-8 text-green-400" />
                <h1 className="text-2xl font-black text-white">Welcome!</h1>
              </div>
              <p className="text-blue-100">Your subscription is now active</p>
            </div>
            <p className="text-slate-600 mb-6">You have full access to all congressional trading data and features.</p>
            <button
              onClick={() => navigate('/dashboard')}
              className="w-full bg-blue-900 hover:bg-blue-800 text-white font-bold py-3 px-6 transition-colors"
            >
              Go to Dashboard
            </button>
          </>
        )}

        {status === 'error' && (
          <>
            <div className="w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-4xl">❌</span>
            </div>
            <h1 className="text-2xl font-black text-slate-900 mb-2">Payment Issue</h1>
            <p className="text-slate-500 mb-6">There was a problem confirming your payment. Please try again or contact support.</p>
            <Link
              to="/subscribe"
              className="block w-full bg-blue-900 hover:bg-blue-800 text-white font-bold py-3 px-6 transition-colors text-center"
            >
              Try Again
            </Link>
          </>
        )}
      </div>
    </div>
  );
};

export default SubscriptionSuccess;
