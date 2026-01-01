import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { User, Mail, CreditCard, Shield, LogOut, AlertTriangle, CheckCircle, XCircle } from 'lucide-react';
import { toast } from 'sonner';

const Account = () => {
  const { user, token, logout, refreshUser, hasActiveSubscription } = useAuth();
  const [cancelLoading, setCancelLoading] = useState(false);
  const [showCancelConfirm, setShowCancelConfirm] = useState(false);
  const navigate = useNavigate();

  const handleCancelSubscription = async () => {
    setCancelLoading(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/subscription/cancel`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        toast.success('Subscription cancelled');
        await refreshUser();
        setShowCancelConfirm(false);
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to cancel subscription');
      }
    } catch (error) {
      toast.error('Failed to cancel subscription');
    } finally {
      setCancelLoading(false);
    }
  };

  const handleReactivate = async () => {
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/subscription/reactivate`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        window.location.href = data.checkout_url;
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to reactivate');
      }
    } catch (error) {
      toast.error('Failed to reactivate subscription');
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/');
    toast.success('Logged out successfully');
  };

  if (!user) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-slate-500 mb-4">Please log in to view your account</p>
          <Link to="/login" className="text-blue-600 hover:text-blue-800 font-bold">
            Go to Login
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 py-12">
      <div className="max-w-2xl mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <Link to="/dashboard" className="text-sm text-slate-500 hover:text-slate-700 mb-2 inline-block">
            ← Back to Dashboard
          </Link>
          <h1 className="text-3xl font-black font-primary uppercase tracking-tight text-slate-900">
            Account Settings
          </h1>
        </div>

        {/* Profile Section */}
        <div className="bg-white border-2 border-slate-200 p-6 mb-6">
          <h2 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
            <User className="w-5 h-5" />
            Profile
          </h2>
          <div className="space-y-4">
            <div>
              <label className="block text-xs font-mono text-slate-500 uppercase mb-1">Name</label>
              <p className="text-slate-900 font-medium">{user.name || 'Not set'}</p>
            </div>
            <div>
              <label className="block text-xs font-mono text-slate-500 uppercase mb-1">Email</label>
              <div className="flex items-center gap-2">
                <Mail className="w-4 h-4 text-slate-400" />
                <p className="text-slate-900">{user.email}</p>
                {user.email_verified ? (
                  <span className="text-xs bg-green-100 text-green-700 px-2 py-0.5 font-bold">VERIFIED</span>
                ) : (
                  <span className="text-xs bg-yellow-100 text-yellow-700 px-2 py-0.5 font-bold">UNVERIFIED</span>
                )}
              </div>
            </div>
            {user.is_admin && (
              <div className="flex items-center gap-2 text-blue-600">
                <Shield className="w-4 h-4" />
                <span className="text-sm font-bold">Admin Account</span>
              </div>
            )}
          </div>
        </div>

        {/* Subscription Section */}
        <div className="bg-white border-2 border-slate-200 p-6 mb-6">
          <h2 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
            <CreditCard className="w-5 h-5" />
            Subscription
          </h2>
          
          <div className="flex items-center justify-between p-4 bg-slate-50 border border-slate-200 mb-4">
            <div>
              <p className="font-bold text-slate-900">Pro Membership</p>
              <p className="text-sm text-slate-500">$8.99/month</p>
            </div>
            <div className="flex items-center gap-2">
              {user.subscription_status === 'active' ? (
                <>
                  <CheckCircle className="w-5 h-5 text-green-600" />
                  <span className="font-bold text-green-600">Active</span>
                </>
              ) : user.subscription_status === 'cancelled' ? (
                <>
                  <XCircle className="w-5 h-5 text-red-600" />
                  <span className="font-bold text-red-600">Cancelled</span>
                </>
              ) : (
                <>
                  <XCircle className="w-5 h-5 text-slate-400" />
                  <span className="font-bold text-slate-500">Inactive</span>
                </>
              )}
            </div>
          </div>

          {user.subscription_status === 'active' && !user.is_admin && (
            <>
              {!showCancelConfirm ? (
                <button
                  onClick={() => setShowCancelConfirm(true)}
                  className="text-red-600 hover:text-red-800 text-sm font-bold"
                >
                  Cancel Subscription
                </button>
              ) : (
                <div className="bg-red-50 border border-red-200 p-4">
                  <div className="flex items-start gap-3 mb-4">
                    <AlertTriangle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                    <div>
                      <p className="font-bold text-red-800">Cancel Subscription?</p>
                      <p className="text-sm text-red-600">
                        You will lose access to the dashboard and all premium features.
                      </p>
                    </div>
                  </div>
                  <div className="flex gap-3">
                    <button
                      onClick={handleCancelSubscription}
                      disabled={cancelLoading}
                      className="bg-red-600 hover:bg-red-700 disabled:bg-red-300 text-white font-bold py-2 px-4 text-sm transition-colors"
                    >
                      {cancelLoading ? 'Cancelling...' : 'Yes, Cancel'}
                    </button>
                    <button
                      onClick={() => setShowCancelConfirm(false)}
                      className="bg-slate-200 hover:bg-slate-300 text-slate-700 font-bold py-2 px-4 text-sm transition-colors"
                    >
                      Keep Subscription
                    </button>
                  </div>
                </div>
              )}
            </>
          )}

          {(user.subscription_status === 'cancelled' || user.subscription_status === 'inactive') && !user.is_admin && (
            <button
              onClick={handleReactivate}
              className="w-full bg-blue-900 hover:bg-blue-800 text-white font-bold py-3 px-6 transition-colors"
            >
              {user.subscription_status === 'cancelled' ? 'Reactivate Subscription' : 'Subscribe Now'}
            </button>
          )}

          {user.is_admin && (
            <p className="text-sm text-slate-500">Admin accounts have unlimited access.</p>
          )}
        </div>

        {/* Security Section */}
        <div className="bg-white border-2 border-slate-200 p-6 mb-6">
          <h2 className="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Shield className="w-5 h-5" />
            Security
          </h2>
          <Link
            to="/forgot-password"
            className="text-blue-600 hover:text-blue-800 text-sm font-bold"
          >
            Change Password
          </Link>
        </div>

        {/* Logout */}
        <button
          onClick={handleLogout}
          className="w-full bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold py-3 px-6 transition-colors flex items-center justify-center gap-2"
        >
          <LogOut className="w-5 h-5" />
          Sign Out
        </button>
      </div>
    </div>
  );
};

export default Account;
