import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { TrendingUp, Users, Home, Bell, X, Plus, Trash2 } from 'lucide-react';
import { toast } from 'sonner';
import { alertsAPI } from '../services/alertsAPI';
import { tradesAPI } from '../services/api';

const Navigation = () => {
  const location = useLocation();
  const [showAlertsModal, setShowAlertsModal] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [triggeredAlerts, setTriggeredAlerts] = useState([]);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [politicians, setPoliticians] = useState([]);
  const [tickers, setTickers] = useState([]);
  
  const [newAlert, setNewAlert] = useState({
    alert_type: 'politician',
    politician_name: '',
    ticker: '',
    transaction_type: '',
  });

  const isActive = (path) => location.pathname === path;

  useEffect(() => {
    if (showAlertsModal) {
      fetchAlerts();
      fetchTriggeredAlerts();
      fetchPoliticiansAndTickers();
    }
  }, [showAlertsModal]);

  const fetchAlerts = async () => {
    try {
      const data = await alertsAPI.getAlerts();
      setAlerts(data.alerts);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    }
  };

  const fetchTriggeredAlerts = async () => {
    try {
      const data = await alertsAPI.getTriggeredAlerts(10);
      setTriggeredAlerts(data.triggered_alerts);
    } catch (error) {
      console.error('Error fetching triggered alerts:', error);
    }
  };

  const fetchPoliticiansAndTickers = async () => {
    try {
      const [politiciansData, stocksData] = await Promise.all([
        tradesAPI.getPoliticians(200),
        tradesAPI.getTrendingStocks(),
      ]);
      setPoliticians(politiciansData.politicians);
      setTickers(stocksData.stocks.map(s => s.ticker));
    } catch (error) {
      console.error('Error fetching data:', error);
    }
  };

  const handleCreateAlert = async () => {
    try {
      const alertData = { ...newAlert };
      
      if (alertData.alert_type === 'politician' && !alertData.politician_name) {
        toast.error('Please select a politician');
        return;
      }
      if (alertData.alert_type === 'ticker' && !alertData.ticker) {
        toast.error('Please select a ticker');
        return;
      }
      if (alertData.alert_type === 'transaction_type' && !alertData.transaction_type) {
        toast.error('Please select a transaction type');
        return;
      }

      await alertsAPI.createAlert(alertData);
      toast.success('Alert created successfully!');
      setShowCreateForm(false);
      setNewAlert({
        alert_type: 'politician',
        politician_name: '',
        ticker: '',
        transaction_type: '',
      });
      fetchAlerts();
    } catch (error) {
      toast.error('Failed to create alert');
      console.error('Error creating alert:', error);
    }
  };

  const handleDeleteAlert = async (alertId) => {
    try {
      await alertsAPI.deleteAlert(alertId);
      toast.success('Alert deleted successfully');
      fetchAlerts();
    } catch (error) {
      toast.error('Failed to delete alert');
      console.error('Error deleting alert:', error);
    }
  };

  const getAlertDescription = (alert) => {
    if (alert.alert_type === 'politician') {
      return `New trades by ${alert.politician_name}`;
    } else if (alert.alert_type === 'ticker') {
      return `Congressional trades on ${alert.ticker}`;
    } else if (alert.alert_type === 'transaction_type') {
      return `All ${alert.transaction_type} transactions`;
    }
    return 'Unknown alert type';
  };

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
              className="flex items-center gap-2 font-mono text-sm uppercase tracking-wider text-slate-600 hover:text-blue-900 transition-colors relative"
              data-testid="nav-alerts"
            >
              <Bell className="w-4 h-4" />
              Alerts
              {triggeredAlerts.length > 0 && (
                <span className="absolute -top-1 -right-1 bg-red-600 text-white text-xs rounded-full w-4 h-4 flex items-center justify-center font-bold">
                  {triggeredAlerts.length}
                </span>
              )}
            </button>
          </div>
        </div>
      </nav>

      {/* Alerts Modal */}
      {showAlertsModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" onClick={() => setShowAlertsModal(false)}>
          <div className="bg-white border-2 border-slate-200 p-8 max-w-4xl w-full max-h-[90vh] overflow-y-auto" onClick={(e) => e.stopPropagation()} data-testid="alerts-modal">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-3xl font-black font-primary uppercase tracking-tight text-slate-900">Trade Alerts</h2>
                <p className="text-sm font-mono text-slate-500 mt-1">Manage Your Congressional Trading Notifications</p>
              </div>
              <button
                onClick={() => setShowAlertsModal(false)}
                className="text-slate-400 hover:text-slate-900"
                data-testid="close-alerts-modal"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            {/* Create Alert Button */}
            {!showCreateForm && (
              <button
                onClick={() => setShowCreateForm(true)}
                className="btn-primary w-full mb-6 flex items-center justify-center gap-2"
                data-testid="create-alert-button"
              >
                <Plus className="w-4 h-4" />
                Create New Alert
              </button>
            )}

            {/* Create Alert Form */}
            {showCreateForm && (
              <div className="border-2 border-blue-900 bg-blue-50 p-6 mb-6" data-testid="create-alert-form">
                <h3 className="text-lg font-black font-primary uppercase mb-4 text-slate-900">New Alert</h3>
                
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-mono uppercase tracking-wider text-slate-700 mb-2">Alert Type</label>
                    <select
                      value={newAlert.alert_type}
                      onChange={(e) => setNewAlert({ ...newAlert, alert_type: e.target.value })}
                      className="input-field w-full"
                      data-testid="alert-type-select"
                    >
                      <option value="politician">Politician Trades</option>
                      <option value="ticker">Stock Trades</option>
                      <option value="transaction_type">Transaction Type</option>
                    </select>
                  </div>

                  {newAlert.alert_type === 'politician' && (
                    <div>
                      <label className="block text-sm font-mono uppercase tracking-wider text-slate-700 mb-2">Select Politician</label>
                      <select
                        value={newAlert.politician_name}
                        onChange={(e) => setNewAlert({ ...newAlert, politician_name: e.target.value })}
                        className="input-field w-full"
                        data-testid="alert-politician-select"
                      >
                        <option value="">Choose a politician...</option>
                        {politicians.map((p, i) => (
                          <option key={i} value={p.name}>{p.name} ({p.party})</option>
                        ))}
                      </select>
                    </div>
                  )}

                  {newAlert.alert_type === 'ticker' && (
                    <div>
                      <label className="block text-sm font-mono uppercase tracking-wider text-slate-700 mb-2">Select Stock Ticker</label>
                      <select
                        value={newAlert.ticker}
                        onChange={(e) => setNewAlert({ ...newAlert, ticker: e.target.value })}
                        className="input-field w-full"
                        data-testid="alert-ticker-select"
                      >
                        <option value="">Choose a ticker...</option>
                        {tickers.map((ticker, i) => (
                          <option key={i} value={ticker}>{ticker}</option>
                        ))}
                      </select>
                    </div>
                  )}

                  {newAlert.alert_type === 'transaction_type' && (
                    <div>
                      <label className="block text-sm font-mono uppercase tracking-wider text-slate-700 mb-2">Transaction Type</label>
                      <select
                        value={newAlert.transaction_type}
                        onChange={(e) => setNewAlert({ ...newAlert, transaction_type: e.target.value })}
                        className="input-field w-full"
                        data-testid="alert-transaction-select"
                      >
                        <option value="">Choose type...</option>
                        <option value="buy">Buy</option>
                        <option value="sell">Sell</option>
                      </select>
                    </div>
                  )}

                  <div className="flex gap-2">
                    <button onClick={handleCreateAlert} className="btn-primary flex-1" data-testid="save-alert-button">
                      Save Alert
                    </button>
                    <button 
                      onClick={() => setShowCreateForm(false)} 
                      className="btn-secondary"
                      data-testid="cancel-alert-button"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* Active Alerts */}
            <div className="mb-6">
              <h3 className="text-lg font-black font-primary uppercase mb-4 text-slate-900">Your Alerts ({alerts.length})</h3>
              {alerts.length === 0 ? (
                <div className="border border-slate-200 p-6 text-center">
                  <p className="text-sm text-slate-500 font-mono">No alerts configured yet. Create your first alert above!</p>
                </div>
              ) : (
                <div className="space-y-2">
                  {alerts.map((alert, index) => (
                    <div
                      key={alert._id}
                      className="border border-slate-200 p-4 flex items-center justify-between hover:bg-slate-50 transition-colors"
                      data-testid={`alert-item-${index}`}
                    >
                      <div className="flex-1">
                        <p className="font-bold text-sm text-slate-900">{getAlertDescription(alert)}</p>
                        <p className="text-xs text-slate-500 font-mono mt-1">
                          Created: {new Date(alert.created_at).toLocaleDateString()}
                        </p>
                      </div>
                      <button
                        onClick={() => handleDeleteAlert(alert._id)}
                        className="text-red-600 hover:text-red-800 transition-colors"
                        data-testid={`delete-alert-${index}`}
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Recent Triggered Alerts */}
            <div>
              <h3 className="text-lg font-black font-primary uppercase mb-4 text-slate-900">Recent Notifications ({triggeredAlerts.length})</h3>
              {triggeredAlerts.length === 0 ? (
                <div className="border border-slate-200 p-6 text-center">
                  <p className="text-sm text-slate-500 font-mono">No recent notifications</p>
                </div>
              ) : (
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {triggeredAlerts.map((triggered, index) => (
                    <div
                      key={index}
                      className="border-l-4 border-blue-900 bg-blue-50 p-4"
                      data-testid={`triggered-alert-${index}`}
                    >
                      <div className="flex items-start justify-between">
                        <div>
                          <p className="text-sm font-bold text-slate-900">
                            {triggered.trade.politician_name} {triggered.trade.transaction_type} {triggered.trade.ticker}
                          </p>
                          <p className="text-xs text-slate-600 mt-1">{triggered.trade.amount}</p>
                          <p className="text-xs text-slate-500 font-mono mt-1">
                            {new Date(triggered.triggered_at).toLocaleString()}
                          </p>
                        </div>
                        <span className="px-2 py-1 bg-blue-900 text-white text-xs font-bold font-mono">ALERT</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <button
              onClick={() => setShowAlertsModal(false)}
              className="btn-secondary w-full mt-6"
              data-testid="alerts-close-button"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </>
  );
};

export default Navigation;