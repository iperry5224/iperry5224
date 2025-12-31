import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { TrendingUp, Users, Home } from 'lucide-react';

const Navigation = () => {
  const location = useLocation();

  const isActive = (path) => location.pathname === path;

  return (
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
            className="flex items-center gap-2 font-mono text-sm uppercase tracking-wider text-slate-600 hover:text-blue-900 transition-colors"
            data-testid="nav-alerts"
          >
            <TrendingUp className="w-4 h-4" />
            Alerts
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;