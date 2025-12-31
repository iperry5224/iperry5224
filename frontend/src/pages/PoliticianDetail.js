import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { tradesAPI } from '../services/api';
import { User, TrendingUp, TrendingDown, ArrowLeft, Activity } from 'lucide-react';
import { toast } from 'sonner';

const PoliticianDetail = () => {
  const { name } = useParams();
  const [politician, setPolitician] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  useEffect(() => {
    fetchPoliticianData();
  }, [name]);

  const fetchPoliticianData = async () => {
    try {
      setLoading(true);
      const data = await tradesAPI.getPoliticianDetail(name);
      setPolitician(data);
    } catch (error) {
      console.error('Error fetching politician data:', error);
      toast.error('Failed to load politician data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50" data-testid="politician-loading">
        <div className="text-center">
          <Activity className="w-12 h-12 text-blue-900 animate-pulse mx-auto mb-4" />
          <p className="font-mono text-slate-600 uppercase tracking-wider">Loading Profile...</p>
        </div>
      </div>
    );
  }

  if (!politician) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50" data-testid="politician-not-found">
        <div className="text-center">
          <p className="font-mono text-slate-600">Politician not found</p>
          <Link to="/dashboard" className="btn-primary mt-4 inline-block">
            Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50" data-testid="politician-detail">
      <div className="container mx-auto px-6 py-8">
        {/* Back Button */}
        <Link to="/dashboard" className="inline-flex items-center gap-2 text-slate-600 hover:text-blue-900 font-mono text-sm mb-6" data-testid="back-button">
          <ArrowLeft className="w-4 h-4" />
          Back to Dashboard
        </Link>

        {/* Header */}
        <div className="bg-white border border-slate-200 p-8 mb-8">
          <div className="flex items-start gap-6">
            <img 
              src={`https://ui-avatars.com/api/?name=${encodeURIComponent(politician.name)}&size=128&background=1E3A8A&color=fff&bold=true`}
              alt={politician.name}
              className="w-32 h-32 rounded-full border-4 border-slate-200 shadow-lg flex-shrink-0"
            />
            <div className="flex-1">
              <h1 className="text-4xl font-black font-primary uppercase tracking-tight text-slate-900 mb-2" data-testid="politician-name">
                {politician.name}
              </h1>
              <p className="text-lg font-mono text-slate-600 mb-4" data-testid="politician-party">{politician.party}</p>
              
              <div className="grid grid-cols-3 gap-8">
                <div data-testid="total-trades-stat">
                  <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-1">Total Trades</p>
                  <p className="text-3xl font-bold font-mono text-slate-900">{politician.total_trades}</p>
                </div>
                <div data-testid="buy-trades-stat">
                  <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-1">Buys</p>
                  <p className="text-3xl font-bold font-mono text-blue-600">{politician.buy_count}</p>
                </div>
                <div data-testid="sell-trades-stat">
                  <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-1">Sells</p>
                  <p className="text-3xl font-bold font-mono text-red-600">{politician.sell_count}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Trading Activity */}
        <div className="bg-white border border-slate-200">
          <div className="border-b border-slate-200 p-6">
            <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">Trading Activity</h2>
            <p className="text-sm font-mono text-slate-500 mt-1">Recent Transactions</p>
          </div>

          <div className="divide-y divide-slate-100" data-testid="politician-trades-list">
            {politician.recent_trades && politician.recent_trades.length > 0 ? (
              politician.recent_trades.map((trade, index) => (
                <div key={index} className="p-6 hover:bg-slate-50 transition-colors" data-testid={`politician-trade-${index}`}>
                  <div className="flex items-start justify-between mb-3">
                    <Link
                      to={`/stock/${trade.ticker}`}
                      className="text-xl font-mono font-bold text-blue-900 hover:underline"
                      data-testid={`trade-ticker-${index}`}
                    >
                      {trade.ticker}
                    </Link>
                    <span
                      className={`px-4 py-1 text-xs font-bold font-mono uppercase ${
                        trade.transaction_type === 'buy'
                          ? 'bg-blue-100 text-blue-900'
                          : 'bg-red-100 text-red-900'
                      }`}
                      data-testid={`trade-type-${index}`}
                    >
                      {trade.transaction_type}
                    </span>
                  </div>
                  <p className="text-slate-600 mb-3">{trade.company_name}</p>
                  <div className="grid grid-cols-3 gap-4">
                    <div>
                      <p className="text-xs font-mono uppercase tracking-wider text-slate-500 mb-1">Amount</p>
                      <p className="font-mono font-bold text-slate-900">{trade.amount || 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-xs font-mono uppercase tracking-wider text-slate-500 mb-1">Transaction Date</p>
                      <p className="font-mono text-slate-900">{trade.transaction_date}</p>
                    </div>
                    <div>
                      <p className="text-xs font-mono uppercase tracking-wider text-slate-500 mb-1">Owner</p>
                      <p className="font-mono text-slate-900">{trade.owner || 'Self'}</p>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="p-8 text-center text-slate-500">
                <p className="font-mono">No trades available</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PoliticianDetail;