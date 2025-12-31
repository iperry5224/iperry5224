import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { tradesAPI } from '../services/api';
import { TrendingUp, TrendingDown, Activity, ArrowLeft, DollarSign } from 'lucide-react';
import { toast } from 'sonner';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const StockDetail = () => {
  const { ticker } = useParams();
  const [stockData, setStockData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  useEffect(() => {
    fetchStockData();
  }, [ticker]);

  const fetchStockData = async () => {
    try {
      setLoading(true);
      const data = await tradesAPI.getStockDetail(ticker);
      setStockData(data);
    } catch (error) {
      console.error('Error fetching stock data:', error);
      toast.error('Failed to load stock data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50" data-testid="stock-loading">
        <div className="text-center">
          <Activity className="w-12 h-12 text-blue-900 animate-pulse mx-auto mb-4" />
          <p className="font-mono text-slate-600 uppercase tracking-wider">Loading Stock Data...</p>
        </div>
      </div>
    );
  }

  if (!stockData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50" data-testid="stock-not-found">
        <div className="text-center">
          <p className="font-mono text-slate-600">Stock not found</p>
          <Link to="/dashboard" className="btn-primary mt-4 inline-block">
            Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const quote = stockData.quote;

  return (
    <div className="min-h-screen bg-slate-50" data-testid="stock-detail">
      <div className="container mx-auto px-6 py-8">
        {/* Back Button */}
        <Link to="/dashboard" className="inline-flex items-center gap-2 text-slate-600 hover:text-blue-900 font-mono text-sm mb-6" data-testid="back-button">
          <ArrowLeft className="w-4 h-4" />
          Back to Dashboard
        </Link>

        {/* Stock Header */}
        <div className="bg-white border border-slate-200 p-8 mb-8">
          <div className="flex items-start justify-between mb-6">
            <div>
              <h1 className="text-5xl font-black font-primary uppercase tracking-tight text-slate-900 mb-2" data-testid="stock-ticker">
                {stockData.ticker}
              </h1>
              {quote && (
                <div className="flex items-baseline gap-4 mt-4">
                  <p className="text-4xl font-bold font-mono text-slate-900" data-testid="stock-price">
                    ${quote.price.toFixed(2)}
                  </p>
                  <p
                    className={`text-xl font-mono font-bold ${
                      quote.change >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}
                    data-testid="stock-change"
                  >
                    {quote.change >= 0 ? '+' : ''}{quote.change.toFixed(2)} ({quote.change_percent.toFixed(2)}%)
                  </p>
                </div>
              )}
            </div>
            {quote && quote.change >= 0 ? (
              <TrendingUp className="w-12 h-12 text-green-600" />
            ) : (
              <TrendingDown className="w-12 h-12 text-red-600" />
            )}
          </div>

          <div className="grid grid-cols-4 gap-8 pt-6 border-t border-slate-200">
            <div data-testid="congressional-trades-stat">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-1">Congressional Trades</p>
              <p className="text-3xl font-bold font-mono text-slate-900">{stockData.total_trades}</p>
            </div>
            <div data-testid="buy-count-stat">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-1">Buys</p>
              <p className="text-3xl font-bold font-mono text-blue-600">{stockData.buy_count}</p>
            </div>
            <div data-testid="sell-count-stat">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-1">Sells</p>
              <p className="text-3xl font-bold font-mono text-red-600">{stockData.sell_count}</p>
            </div>
            <div data-testid="politicians-count-stat">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500 mb-1">Politicians Trading</p>
              <p className="text-3xl font-bold font-mono text-slate-900">{stockData.politicians_trading?.length || 0}</p>
            </div>
          </div>
        </div>

        {/* Congressional Activity */}
        <div className="bg-white border border-slate-200 mb-8">
          <div className="border-b border-slate-200 p-6">
            <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">Congressional Activity</h2>
            <p className="text-sm font-mono text-slate-500 mt-1">Recent Trades by Politicians</p>
          </div>

          <div className="divide-y divide-slate-100" data-testid="stock-trades-list">
            {stockData.congressional_trades && stockData.congressional_trades.length > 0 ? (
              stockData.congressional_trades.map((trade, index) => (
                <div key={index} className="p-6 hover:bg-slate-50 transition-colors" data-testid={`stock-trade-${index}`}>
                  <div className="flex items-start justify-between mb-3">
                    <Link
                      to={`/politician/${encodeURIComponent(trade.politician_name)}`}
                      className="text-lg font-bold text-slate-900 hover:text-blue-900 transition-colors"
                      data-testid={`trade-politician-${index}`}
                    >
                      {trade.politician_name}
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
                  <p className="text-sm font-mono text-slate-600 mb-3">{trade.politician_party}</p>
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
                      <p className="text-xs font-mono uppercase tracking-wider text-slate-500 mb-1">Filing Date</p>
                      <p className="font-mono text-slate-900">{trade.filing_date}</p>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="p-8 text-center text-slate-500">
                <p className="font-mono">No congressional trades found</p>
              </div>
            )}
          </div>
        </div>

        {/* Trading Politicians */}
        {stockData.politicians_trading && stockData.politicians_trading.length > 0 && (
          <div className="bg-white border border-slate-200">
            <div className="border-b border-slate-200 p-6">
              <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">Active Politicians</h2>
              <p className="text-sm font-mono text-slate-500 mt-1">Politicians Trading This Stock</p>
            </div>
            <div className="p-6 grid grid-cols-2 md:grid-cols-4 gap-4">
              {stockData.politicians_trading.map((politician, index) => (
                <Link
                  key={index}
                  to={`/politician/${encodeURIComponent(politician)}`}
                  className="bg-slate-50 border border-slate-200 p-4 hover:border-blue-900 hover:bg-white transition-all"
                  data-testid={`politician-${index}`}
                >
                  <p className="font-bold text-sm text-slate-900">{politician}</p>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default StockDetail;