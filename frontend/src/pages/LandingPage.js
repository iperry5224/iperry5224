import React from 'react';
import { Link } from 'react-router-dom';
import { TrendingUp, Users, Bell, ArrowRight, Eye, Shield } from 'lucide-react';
import { motion } from 'framer-motion';

const LandingPage = () => {
  return (
    <div className="min-h-screen bg-slate-50">
      {/* Hero Section - White Background */}
      <section className="relative min-h-screen flex flex-col items-center justify-center overflow-hidden bg-white pt-16">
        <div className="absolute inset-0 grid-pattern opacity-10"></div>

        <div className="relative z-10 container mx-auto px-8 py-20">
          {/* Centered Logo at Top */}
          <motion.div
            initial={{ opacity: 0, y: -30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
            className="text-center mb-16"
            data-testid="hero-logo"
          >
            <img 
              src="https://customer-assets.emergentagent.com/job_3301aad4-58ea-4eb2-a9c8-f5b14a960f64/artifacts/pi5x3re5_white_option23_notagline.png" 
              alt="0ption23 Logo" 
              className="h-96 w-auto mx-auto"
            />
          </motion.div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-start">
            {/* Left Side - Content */}
            <motion.div
              initial={{ opacity: 0, x: -30 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.8, delay: 0.2 }}
              className="lg:pr-8"
            >
              <p className="text-3xl md:text-4xl lg:text-5xl font-mono tracking-wider text-blue-900 mb-8 font-black whitespace-nowrap" data-testid="hero-tagline">
                CONGRESSIONAL TRADING INTELLIGENCE
              </p>

              <p className="text-xl text-slate-700 max-w-xl mb-12 leading-relaxed">
                Track real-time stock trades made by U.S. Congressmen and Representatives. 
                Make informed decisions based on the same intelligence that moves markets.
              </p>

              <div className="flex justify-center">
                <Link
                  to="/dashboard"
                  data-testid="hero-cta-button"
                  className="inline-flex items-center gap-3 bg-red-600 text-white hover:bg-red-700 px-8 py-4 font-bold text-lg uppercase tracking-wider transition-all"
                  style={{ boxShadow: '6px 6px 0px 0px rgba(0,0,0,1)' }}
                >
                  Access Intelligence
                  <ArrowRight className="w-5 h-5" />
                </Link>
              </div>
            </motion.div>

            {/* Right Side - Trader Image */}
            <motion.div
              initial={{ opacity: 0, x: 30 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.8, delay: 0.4 }}
              className="relative flex justify-center lg:justify-end mb-16 lg:mt-12"
            >
              <div className="relative w-[30%]">
                <img 
                  src="https://images.unsplash.com/photo-1752486268300-1bb7d6d9867d?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDk1ODB8MHwxfHNlYXJjaHwyfHxiaXJhY2lhbCUyMG1peGVkJTIwcmFjZSUyMGJ1c2luZXNzbWFuJTIwcHJvZmVzc2lvbmFsJTIwZ2xhc3NlcyUyMHBvcnRyYWl0JTIwY29uZmlkZW50fGVufDB8fHx8MTc2NzIxNzUzMXww&ixlib=rb-4.1.0&q=85"
                  alt="Professional Stock Trader"
                  className="w-full h-auto border-4 border-slate-200 shadow-2xl relative z-10"
                />
                <div className="absolute -bottom-16 left-0 right-0 bg-blue-900 text-white p-4 z-0">
                  <p className="font-black font-primary text-xs uppercase">Real-Time Congressional Insights</p>
                  <p className="text-[10px] font-mono mt-1">Track every trade. Make smarter decisions.</p>
                </div>
              </div>
            </motion.div>
          </div>
        </div>

        {/* Scroll indicator */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1, duration: 1 }}
          className="absolute bottom-8 left-1/2 transform -translate-x-1/2"
        >
          <div className="w-6 h-10 border-2 border-slate-300 rounded-full flex items-start justify-center p-2">
            <motion.div
              animate={{ y: [0, 12, 0] }}
              transition={{ duration: 1.5, repeat: Infinity }}
              className="w-1 h-2 bg-slate-400 rounded-full"
            ></motion.div>
          </div>
        </motion.div>
      </section>

      {/* Features Section - Blue Background */}
      <section 
        className="py-24 relative overflow-hidden" 
        data-testid="features-section"
        style={{
          background: 'linear-gradient(135deg, #1E3A8A 0%, #2563eb 100%)'
        }}
      >
        <div className="absolute inset-0 grid-pattern opacity-10"></div>
        
        <div className="container mx-auto px-8 relative z-10">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-black font-primary uppercase tracking-tight text-white mb-4">
              Market Intelligence at Your Fingertips
            </h2>
            <p className="text-lg text-blue-100 max-w-2xl mx-auto">
              Professional-grade tools for tracking congressional trading activity
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="bg-white/10 backdrop-blur-sm border border-white/20 p-8 hover:bg-white/20 transition-all group"
              data-testid="feature-realtime"
            >
              <motion.div 
                className="w-16 h-16 bg-white flex items-center justify-center mb-6 relative overflow-hidden"
                whileHover={{ scale: 1.1, rotate: 5 }}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <motion.div
                  animate={{ 
                    scale: [1, 1.2, 1],
                    opacity: [0.5, 0.8, 0.5]
                  }}
                  transition={{ 
                    duration: 2,
                    repeat: Infinity,
                    ease: "easeInOut"
                  }}
                  className="absolute inset-0 bg-blue-400 blur-xl"
                />
                <Eye className="w-8 h-8 text-blue-900 relative z-10" />
              </motion.div>
              <h3 className="text-2xl font-black font-primary uppercase mb-4 text-white group-hover:text-blue-100 transition-colors">Real-Time Tracking</h3>
              <p className="text-blue-100 leading-relaxed">
                Monitor congressional trades as they're filed. Never miss a significant market move from Capitol Hill.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="bg-white/10 backdrop-blur-sm border border-white/20 p-8 hover:bg-white/20 transition-all group"
              data-testid="feature-analysis"
            >
              <motion.div 
                className="w-16 h-16 bg-white flex items-center justify-center mb-6 relative overflow-hidden"
                whileHover={{ scale: 1.1, rotate: -5 }}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <motion.div
                  animate={{ 
                    y: [0, -5, 0],
                  }}
                  transition={{ 
                    duration: 1.5,
                    repeat: Infinity,
                    ease: "easeInOut"
                  }}
                  className="absolute inset-0 bg-green-400 blur-xl opacity-60"
                />
                <motion.div
                  animate={{ 
                    rotate: [0, 360]
                  }}
                  transition={{ 
                    duration: 3,
                    repeat: Infinity,
                    ease: "linear"
                  }}
                >
                  <TrendingUp className="w-8 h-8 text-blue-900 relative z-10" />
                </motion.div>
              </motion.div>
              <h3 className="text-2xl font-black font-primary uppercase mb-4 text-white group-hover:text-blue-100 transition-colors">Deep Analysis</h3>
              <p className="text-blue-100 leading-relaxed">
                Detailed breakdowns of trading patterns, stock performance, and congressional portfolio insights.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="bg-white/10 backdrop-blur-sm border border-white/20 p-8 hover:bg-white/20 transition-all group"
              data-testid="feature-alerts"
            >
              <motion.div 
                className="w-16 h-16 bg-white flex items-center justify-center mb-6 relative overflow-hidden"
                whileHover={{ scale: 1.1 }}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <motion.div
                  animate={{ 
                    scale: [1, 1.3, 1],
                    opacity: [0.4, 0.7, 0.4]
                  }}
                  transition={{ 
                    duration: 1,
                    repeat: Infinity,
                    ease: "easeInOut"
                  }}
                  className="absolute inset-0 bg-red-400 blur-xl"
                />
                <motion.div
                  animate={{ 
                    rotate: [-10, 10, -10]
                  }}
                  transition={{ 
                    duration: 0.5,
                    repeat: Infinity,
                    ease: "easeInOut"
                  }}
                >
                  <Bell className="w-8 h-8 text-blue-900 relative z-10" />
                </motion.div>
              </motion.div>
              <h3 className="text-2xl font-black font-primary uppercase mb-4 text-white group-hover:text-blue-100 transition-colors">Smart Alerts</h3>
              <p className="text-blue-100 leading-relaxed">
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