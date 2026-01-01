import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Check, TrendingUp, CreditCard, Shield, Zap } from 'lucide-react';
import { toast } from 'sonner';

const Subscribe = () => {
  const [loading, setLoading] = useState(false);
  const { user, token, hasActiveSubscription } = useAuth();
  const navigate = useNavigate();

  // If already subscribed, redirect to dashboard
  React.useEffect(() => {
    if (hasActiveSubscription()) {
      navigate('/dashboard');
    }
  }, [hasActiveSubscription, navigate]);

  const handleSubscribe = async () => {
    if (!user) {
      navigate('/login');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/subscription/checkout`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to create checkout session');
      }

      const data = await response.json();
      
      // Redirect to Stripe Checkout
      window.location.href = data.checkout_url;
    } catch (error) {
      toast.error(error.message || 'Failed to start checkout');
      setLoading(false);
    }
  };

  const features = [
    'Real-time congressional trade tracking',
    'Filter by politician, ticker, party',
    'Interactive sector breakdown charts',
    'Custom trade alerts',
    'Full trade history access',
    'Trading education resources',
  ];

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <div className="bg-white border-2 border-slate-200 p-8 w-full max-w-lg shadow-lg">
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
        </div>

        {/* Pricing Card */}
        <div className="border-2 border-blue-200 bg-blue-50 p-6 mb-6">
          <div className="text-center mb-6">
            <p className="text-sm font-mono text-blue-600 uppercase mb-2">Pro Membership</p>
            <div className="flex items-baseline justify-center gap-1">
              <span className="text-5xl font-black text-blue-900">$8.99</span>
              <span className="text-slate-500">/month</span>
            </div>
          </div>

          {/* Features */}
          <ul className="space-y-3 mb-6">
            {features.map((feature, index) => (
              <li key={index} className="flex items-center gap-3">
                <Check className="w-5 h-5 text-green-600 flex-shrink-0" />
                <span className="text-slate-700">{feature}</span>
              </li>
            ))}
          </ul>

          {/* Subscribe Button */}
          <button
            onClick={handleSubscribe}
            disabled={loading}
            className="w-full bg-blue-900 hover:bg-blue-800 disabled:bg-slate-300 text-white font-bold py-4 px-6 transition-colors flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <span className="animate-spin">⏳</span>
                Processing...
              </>
            ) : (
              <>
                <CreditCard className="w-5 h-5" />
                Subscribe Now
              </>
            )}
          </button>
        </div>

        {/* Trust badges */}
        <div className="flex items-center justify-center gap-6 text-slate-400">
          <div className="flex items-center gap-1">
            <Shield className="w-4 h-4" />
            <span className="text-xs">Secure</span>
          </div>
          <div className="flex items-center gap-1">
            <Zap className="w-4 h-4" />
            <span className="text-xs">Instant Access</span>
          </div>
          <div className="flex items-center gap-1">
            <CreditCard className="w-4 h-4" />
            <span className="text-xs">Stripe</span>
          </div>
        </div>

        {/* User info */}
        {user && (
          <div className="mt-6 text-center text-sm text-slate-500">
            Subscribing as <strong>{user.email}</strong>
          </div>
        )}

        {/* Back link */}
        <div className="mt-6 text-center">
          <Link to="/" className="text-sm text-slate-400 hover:text-slate-600">
            ← Back to home
          </Link>
        </div>
      </div>
    </div>
  );
};

export default Subscribe;
