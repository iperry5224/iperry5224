import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { CheckCircle } from 'lucide-react';

const SubscriptionSuccessPreview = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <div className="bg-white border-2 border-slate-200 w-full max-w-md shadow-lg text-center overflow-hidden">
        {/* Success State with White Logo */}
        <div className="bg-blue-900 p-6">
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
        <div className="p-8">
          <p className="text-slate-600 mb-6">You have full access to all congressional trading data and features.</p>
          <button
            onClick={() => navigate('/dashboard')}
            className="w-full bg-blue-900 hover:bg-blue-800 text-white font-bold py-3 px-6 transition-colors"
          >
            Go to Dashboard
          </button>
        </div>
      </div>
    </div>
  );
};

export default SubscriptionSuccessPreview;
