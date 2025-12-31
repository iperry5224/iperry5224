import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Activity, TrendingUp, Users, Home } from 'lucide-react';

const Navigation = () => {
  const location = useLocation();

  const isActive = (path) => location.pathname === path;

  return (
    <nav className="h-16 bg-white border-b border-slate-200 flex items-center px-6 sticky top-0 z-50 backdrop-blur-md bg-white/80">
      <div className="container mx-auto flex items-center justify-between">
        <Link to="/dashboard" className="flex items-center gap-3" data-testid="nav-logo">
          <div className="w-10 h-10 bg-blue-900 flex items-center justify-center">
            <Activity className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-black font-mono tracking-tight uppercase text-slate-900" style={{ fontFeatureSettings: "'zero' 1" }}>0ption23</h1>
            <p className="text-xs font-mono tracking-wider text-slate-500">CONGRESSIONAL TRADING INTELLIGENCE</p>
          </div>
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