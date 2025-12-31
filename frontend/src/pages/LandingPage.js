import React from 'react';
import { Link } from 'react-router-dom';
import { Activity, TrendingUp, Users, Bell, ArrowRight, Eye, Shield } from 'lucide-react';
import { motion } from 'framer-motion';

const LandingPage = () => {
  return (
    <div className="min-h-screen bg-slate-50">
      {/* Hero Section */}
      <section
        className="relative min-h-screen flex items-center justify-center overflow-hidden"
        style={{
          backgroundImage: 'url(https://images.unsplash.com/photo-1718243816206-a63f6159a866?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwxfHx1cyUyMGNhcGl0b2wlMjBidWlsZGluZyUyMGFyY2hpdGVjdHVyZXxlbnwwfHx8fDE3NjcxNDc1NjZ8MA&ixlib=rb-4.1.0&q=85)',
          backgroundSize: 'cover',
          backgroundPosition: 'center',
        }}
      >
        <div className="absolute inset-0 bg-gradient-to-br from-blue-900/95 via-blue-800/90 to-slate-900/95"></div>
        <div className="absolute inset-0 grid-pattern opacity-20"></div>

        <div className="relative z-10 container mx-auto px-8 py-20">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="text-center"
          >
            <div className="inline-flex items-center gap-3 mb-8" data-testid="hero-logo">
              <div className="w-16 h-16 bg-white flex items-center justify-center">
                <Activity className="w-10 h-10 text-blue-900" />
              </div>
            </div>

            <h1 className="text-6xl md:text-8xl font-black font-mono tracking-tight uppercase text-white mb-6" data-testid="hero-title" style={{ fontFeatureSettings: "'zero' 1" }}>
              0ption23
            </h1>
            <p className="text-2xl md:text-3xl font-mono tracking-wider text-blue-100 mb-12" data-testid="hero-tagline">
              CONGRESSIONAL TRADING INTELLIGENCE
            </p>

            <p className="text-xl text-slate-200 max-w-3xl mx-auto mb-12 leading-relaxed">
              Track real-time stock trades made by U.S. Congressmen and Representatives. 
              Make informed decisions based on the same intelligence that moves markets.
            </p>

            <Link
              to="/dashboard"
              data-testid="hero-cta-button"
              className="inline-flex items-center gap-3 bg-red-600 text-white hover:bg-red-700 px-8 py-4 font-bold text-lg uppercase tracking-wider transition-all"
              style={{ boxShadow: '6px 6px 0px 0px rgba(0,0,0,1)' }}
            >
              Access Intelligence
              <ArrowRight className="w-5 h-5" />
            </Link>
          </motion.div>
        </div>

        {/* Scroll indicator */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1, duration: 1 }}
          className="absolute bottom-8 left-1/2 transform -translate-x-1/2"
        >
          <div className="w-6 h-10 border-2 border-white/50 rounded-full flex items-start justify-center p-2">
            <motion.div
              animate={{ y: [0, 12, 0] }}
              transition={{ duration: 1.5, repeat: Infinity }}
              className="w-1 h-2 bg-white rounded-full"
            ></motion.div>
          </div>
        </motion.div>
      </section>

      {/* Features Section */}
      <section className="py-24 bg-white" data-testid="features-section">
        <div className="container mx-auto px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-black font-primary uppercase tracking-tight text-slate-900 mb-4">
              Market Intelligence at Your Fingertips
            </h2>
            <p className="text-lg text-slate-600 max-w-2xl mx-auto">
              Professional-grade tools for tracking congressional trading activity
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="bg-white border border-slate-200 p-8 hover:border-blue-900 transition-all"
              data-testid="feature-realtime"
            >
              <div className="w-12 h-12 bg-blue-900 flex items-center justify-center mb-6">
                <Eye className="w-6 h-6 text-white" />
              </div>
              <h3 className="text-2xl font-black font-primary uppercase mb-4 text-slate-900">Real-Time Tracking</h3>
              <p className="text-slate-600 leading-relaxed">
                Monitor congressional trades as they're filed. Never miss a significant market move from Capitol Hill.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="bg-white border border-slate-200 p-8 hover:border-blue-900 transition-all"
              data-testid="feature-analysis"
            >
              <div className="w-12 h-12 bg-blue-900 flex items-center justify-center mb-6">
                <TrendingUp className="w-6 h-6 text-white" />
              </div>
              <h3 className="text-2xl font-black font-primary uppercase mb-4 text-slate-900">Deep Analysis</h3>
              <p className="text-slate-600 leading-relaxed">
                Detailed breakdowns of trading patterns, stock performance, and congressional portfolio insights.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="bg-white border border-slate-200 p-8 hover:border-blue-900 transition-all"
              data-testid="feature-alerts"
            >
              <div className="w-12 h-12 bg-blue-900 flex items-center justify-center mb-6">
                <Bell className="w-6 h-6 text-white" />
              </div>
              <h3 className="text-2xl font-black font-primary uppercase mb-4 text-slate-900">Smart Alerts</h3>
              <p className="text-slate-600 leading-relaxed">
                Get notified when key politicians or stocks show significant trading activity.
              </p>
            </motion.div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 bg-slate-900" data-testid="cta-section">
        <div className="container mx-auto px-8 text-center">
          <h2 className="text-4xl md:text-5xl font-black font-primary uppercase tracking-tight text-white mb-6">
            Start Tracking Congressional Trades Today
          </h2>
          <p className="text-xl text-slate-300 mb-12 max-w-2xl mx-auto">
            Join traders who use congressional intelligence to inform their market decisions
          </p>
          <Link
            to="/dashboard"
            data-testid="cta-button"
            className="inline-flex items-center gap-3 bg-red-600 text-white hover:bg-red-700 px-8 py-4 font-bold text-lg uppercase tracking-wider transition-all"
            style={{ boxShadow: '6px 6px 0px 0px rgba(255,255,255,0.2)' }}
          >
            Access Dashboard
            <ArrowRight className="w-5 h-5" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 bg-slate-950 border-t border-slate-800">
        <div className="container mx-auto px-8 text-center">
          <p className="font-mono text-sm text-slate-400 tracking-wider">
            © 2025 0PTION23. CONGRESSIONAL TRADING INTELLIGENCE.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;