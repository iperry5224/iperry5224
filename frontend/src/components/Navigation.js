import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { TrendingUp, Users, Home, Bell, X } from 'lucide-react';

const Navigation = () => {
  const location = useLocation();
  const [showAlertsModal, setShowAlertsModal] = useState(false);

  const isActive = (path) => location.pathname === path;

  return (
    <>
      <nav className="h-16 bg-white border-b border-slate-200 flex items-center px-6 sticky top-0 z-50 backdrop-blur-md bg-white/80">
        <div className="container mx-auto flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center gap-3" data-testid="nav-logo">
            <img 
              src="https://customer-assets.emergentagent.com/job_3301aad4-58ea-4eb2-a9c8-f5b14a960f64/artifacts/pi5x3re5_white_option23_notagline.png" 
              alt="0ption23 Logo" 
              className="h-12 w-auto"
            />
          </Link>

          <div className="flex items-center gap-6">
            <Link
              to="/dashboard"
              data-testid="nav-dashboard"
              className={`flex items-center gap-2 font-mono text-sm uppercase tracking-wider transition-colors ${
                isActive('/dashboard') ? 'text-blue-900 font-bold' : 'text-slate-600 hover:text-blue-900'
              }`}
            >
              <Home className="w-4 h-4" />
              Dashboard
            </Link>
            <button
              onClick={() => setShowAlertsModal(true)}
              className="flex items-center gap-2 font-mono text-sm uppercase tracking-wider text-slate-600 hover:text-blue-900 transition-colors"
              data-testid="nav-alerts"
            >
              <Bell className="w-4 h-4" />
              Alerts
            </button>
          </div>
        </div>
      </nav>

      {/* Alerts Modal */}
      {showAlertsModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setShowAlertsModal(false)}>
          <div className="bg-white border-2 border-slate-200 p-8 max-w-2xl w-full mx-4" onClick={(e) => e.stopPropagation()} data-testid="alerts-modal">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-3xl font-black font-primary uppercase tracking-tight text-slate-900">Trade Alerts</h2>
                <p className="text-sm font-mono text-slate-500 mt-1">Congressional Trading Notifications</p>
              </div>
              <button
                onClick={() => setShowAlertsModal(false)}
                className="text-slate-400 hover:text-slate-900"
                data-testid="close-alerts-modal"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            <div className="space-y-4">
              <div className="border-l-4 border-blue-900 bg-blue-50 p-4">
                <p className="font-bold text-sm text-slate-900 mb-1">🔔 Alert System Coming Soon</p>
                <p className="text-sm text-slate-600">Set up custom alerts for:</p>
                <ul className="list-disc list-inside text-sm text-slate-600 mt-2 space-y-1">
                  <li>New trades by specific politicians</li>
                  <li>Multiple congressional trades on a stock</li>
                  <li>Large transaction amounts</li>
                  <li>Real-time trade notifications</li>
                </ul>
              </div>

              <div className="border border-slate-200 p-4">
                <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-2">Recent Activity</p>
                <div className="space-y-2">
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="text-sm font-bold text-slate-900">Nancy Pelosi bought NVDA</p>
                      <p className="text-xs text-slate-500 font-mono">$1M-$5M • 2024-12-15</p>
                    </div>
                    <span className="px-2 py-1 bg-blue-100 text-blue-900 text-xs font-bold font-mono">NEW</span>
                  </div>
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="text-sm font-bold text-slate-900">Rick Scott bought NVDA</p>
                      <p className="text-xs text-slate-500 font-mono">$1M-$5M • 2024-12-09</p>
                    </div>
                    <span className="px-2 py-1 bg-blue-100 text-blue-900 text-xs font-bold font-mono">NEW</span>
                  </div>
                </div>
              </div>

              <button
                onClick={() => setShowAlertsModal(false)}
                className="btn-primary w-full"
                data-testid="alerts-close-button"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default Navigation;