import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { tradesAPI } from '../services/api';
import { TrendingUp, TrendingDown, Activity, Users, DollarSign, ArrowUpRight, Search, ExternalLink, Newspaper, X, TrendingUpIcon, Brain, BookOpen, BarChart3, PieChart, LineChart, MessageSquare, Send } from 'lucide-react';
import { toast } from 'sonner';
import { motion } from 'framer-motion';
import { PieChart as RechartsPie, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, LineChart as RechartsLine, Line } from 'recharts';
import ColleaguesChat from '../components/ColleaguesChat';

const Dashboard = () => {
  const [statistics, setStatistics] = useState(null);
  const [trades, setTrades] = useState([]);
  const [trendingStocks, setTrendingStocks] = useState([]);
  const [topPoliticians, setTopPoliticians] = useState([]);
  const [allPoliticians, setAllPoliticians] = useState([]);
  const [allTickers, setAllTickers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterTicker, setFilterTicker] = useState('');
  const [filterPolitician, setFilterPolitician] = useState('');
  const [filterType, setFilterType] = useState('');
  const [filterParty, setFilterParty] = useState('');
  const [filterCrypto, setFilterCrypto] = useState(false);
  const [newsSearch, setNewsSearch] = useState('');
  const [showTradeModal, setShowTradeModal] = useState(false);
  const [selectedTrade, setSelectedTrade] = useState(null);
  
  // Live Ticker state
  const [showTickerModal, setShowTickerModal] = useState(false);
  
  // Feedback state
  const [feedbackText, setFeedbackText] = useState('');
  const [feedbackEmail, setFeedbackEmail] = useState('');
  const [feedbackSubmitting, setFeedbackSubmitting] = useState(false);

  // Handle feedback submission
  const handleFeedbackSubmit = async (e) => {
    e.preventDefault();
    if (!feedbackText.trim()) {
      toast.error('Please enter your feedback');
      return;
    }
    
    setFeedbackSubmitting(true);
    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: feedbackText.trim(),
          email: feedbackEmail.trim() || null
        })
      });
      
      if (response.ok) {
        toast.success('Thank you for your feedback!');
        setFeedbackText('');
        setFeedbackEmail('');
      } else {
        toast.error('Failed to submit feedback. Please try again.');
      }
    } catch (error) {
      toast.error('Failed to submit feedback. Please try again.');
    } finally {
      setFeedbackSubmitting(false);
    }
  };

  // Generate dynamic politician list from actual trade data
  const getPoliticianOptions = () => {
    // Get unique politicians from allPoliticians API data
    const politicianSet = new Set();
    
    allPoliticians.forEach(p => {
      if (p.name) {
        // Extract state from party field (e.g., "Democrat Representatives NC14" -> "NC")
        const partyParts = (p.party || '').split(' ');
        let state = '';
        if (partyParts.length > 2) {
          const lastPart = partyParts[partyParts.length - 1];
          // Check if it's a state abbreviation (2 letters or with district number)
          if (lastPart && lastPart.match(/^[A-Z]{2}\d*$/)) {
            state = lastPart.substring(0, 2);
          }
        }
        const displayName = state ? `${p.name} - ${state}` : p.name;
        politicianSet.add(displayName);
      }
    });
    
    return Array.from(politicianSet).sort();
  };

  const politicianOptions = getPoliticianOptions();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  const tradingPlatforms = [
    { name: 'Webull', url: 'https://www.webull.com', description: 'Commission-free trading' },
    { name: 'Forex.com', url: 'https://www.forex.com', description: 'Forex & CFD trading' },
    { name: 'TD Ameritrade', url: 'https://www.tdameritrade.com', description: 'Full-service brokerage' },
    { name: 'E*TRADE', url: 'https://us.etrade.com', description: 'Online investing platform' },
  ];

  const cryptoPlatforms = [
    { name: 'Coinbase', url: 'https://www.coinbase.com', description: 'Buy, sell & trade crypto' },
    { name: 'Binance', url: 'https://www.binance.com', description: 'World\'s largest crypto exchange' },
    { name: 'Kraken', url: 'https://www.kraken.com', description: 'Secure crypto trading' },
    { name: 'Crypto.com', url: 'https://crypto.com', description: 'Crypto trading & rewards' },
  ];

  const newsOutlets = [
    { name: 'Bloomberg Markets', url: 'https://www.bloomberg.com/markets' },
    { name: 'CNBC Markets', url: 'https://www.cnbc.com/markets/' },
    { name: 'Reuters Business', url: 'https://www.reuters.com/business/' },
    { name: 'MarketWatch', url: 'https://www.marketwatch.com' },
    { name: 'Financial Times Markets', url: 'https://www.ft.com/markets' },
    { name: 'Wall Street Journal Markets', url: 'https://www.wsj.com/markets' },
    { name: 'FOX News', url: 'https://www.foxnews.com' },
    { name: 'CNN', url: 'https://www.cnn.com' },
    { name: 'MSNBC', url: 'https://www.msnbc.com' },
    { name: 'The Weather Channel', url: 'https://weather.com' },
  ];

  const financialPodcasts = [
    { name: 'The Dave Ramsey Show', host: 'Dave Ramsey', topic: 'Personal Finance', url: 'https://www.ramseysolutions.com/shows/the-ramsey-show' },
    { name: 'Planet Money', host: 'NPR', topic: 'Economics', url: 'https://www.npr.org/podcasts/510289/planet-money' },
    { name: 'Invest Like the Best', host: 'Patrick O\'Shaughnessy', topic: 'Investing', url: 'https://www.joincolossus.com/episodes?prod-episode-release-desc%5BrefinementList%5D%5BpodcastName%5D%5B0%5D=Invest%20Like%20the%20Best' },
    { name: 'Animal Spirits', host: 'Michael Batnick & Ben Carlson', topic: 'Markets & Life', url: 'https://www.youtube.com/@TheCompoundNews' },
    { name: 'The Indicator', host: 'NPR', topic: 'Daily Economics', url: 'https://www.npr.org/podcasts/510325/the-indicator-from-planet-money' },
    { name: 'Masters in Business', host: 'Barry Ritholtz', topic: 'Finance Leaders', url: 'https://www.bloomberg.com/podcasts/masters_in_business' },
    { name: 'BiggerPockets Money', host: 'Mindy & Scott', topic: 'Financial Independence', url: 'https://www.biggerpockets.com/podcast/money' },
    { name: 'We Study Billionaires', host: 'The Investor\'s Podcast', topic: 'Value Investing', url: 'https://www.theinvestorspodcast.com/we-study-billionaires/' },
    { name: 'Motley Fool Money', host: 'The Motley Fool', topic: 'Stock Market', url: 'https://www.fool.com/podcasts/motley-fool-money/' },
    { name: 'Chat With Traders', host: 'Aaron Fifield', topic: 'Trading Strategies', url: 'https://chatwithtraders.com/' },
    { name: 'The Money Guy Show', host: 'Brian Preston & Bo Hanson', topic: 'Wealth Building', url: 'https://moneyguy.com/podcast/' },
    { name: 'ChooseFI', host: 'Brad & Jonathan', topic: 'Financial Independence', url: 'https://www.choosefi.com/podcast/' },
    { name: 'InvestED', host: 'Phil Town & Danielle Town', topic: 'Rule #1 Investing', url: 'https://www.ruleoneinvesting.com/podcast/' },
    { name: 'Afford Anything', host: 'Paula Pant', topic: 'Real Estate & Investing', url: 'https://affordanything.com/podcast/' },
    { name: 'The Compound', host: 'Josh Brown & Michael Batnick', topic: 'Markets & Investing', url: 'https://www.youtube.com/@TheCompoundNews' },
    { name: 'Rational Reminder', host: 'Ben Felix & Cameron Passmore', topic: 'Evidence-Based Investing', url: 'https://rationalreminder.ca/podcast' },
    { name: 'Millennial Investing', host: 'Robert Leonard', topic: 'Stock Investing', url: 'https://www.theinvestorspodcast.com/millennial-investing/' },
    { name: 'The Peter Schiff Show', host: 'Peter Schiff', topic: 'Economics & Gold', url: 'https://www.schiffradio.com/' },
    { name: 'So Money', host: 'Farnoosh Torabi', topic: 'Personal Finance', url: 'https://www.farnoosh.tv/podcast/' },
    { name: 'Stacking Benjamins', host: 'Joe Saul-Sehy', topic: 'Money & Life', url: 'https://www.stackingbenjamins.com/' },
  ];

  // Sector mapping for common stock tickers
  const sectorMapping = {
    // Technology
    'AAPL': 'Technology', 'MSFT': 'Technology', 'GOOGL': 'Technology', 'GOOG': 'Technology',
    'META': 'Technology', 'NVDA': 'Technology', 'AMD': 'Technology', 'INTC': 'Technology',
    'CRM': 'Technology', 'ORCL': 'Technology', 'ADBE': 'Technology', 'CSCO': 'Technology',
    'IBM': 'Technology', 'NOW': 'Technology', 'PLTR': 'Technology', 'SNOW': 'Technology',
    'NET': 'Technology', 'DDOG': 'Technology', 'ZS': 'Technology', 'CRWD': 'Technology',
    'PANW': 'Technology', 'FTNT': 'Technology', 'AVGO': 'Technology', 'QCOM': 'Technology',
    'TXN': 'Technology', 'MU': 'Technology', 'AMAT': 'Technology', 'LRCX': 'Technology',
    'KLAC': 'Technology', 'MRVL': 'Technology', 'TSM': 'Technology', 'ASML': 'Technology',
    'SOUN': 'Technology', 'AI': 'Technology', 'IONQ': 'Technology', 'QUBT': 'Technology',
    // Healthcare
    'JNJ': 'Healthcare', 'UNH': 'Healthcare', 'PFE': 'Healthcare', 'ABBV': 'Healthcare',
    'MRK': 'Healthcare', 'LLY': 'Healthcare', 'TMO': 'Healthcare', 'ABT': 'Healthcare',
    'DHR': 'Healthcare', 'BMY': 'Healthcare', 'AMGN': 'Healthcare', 'GILD': 'Healthcare',
    'ISRG': 'Healthcare', 'VRTX': 'Healthcare', 'REGN': 'Healthcare', 'ZTS': 'Healthcare',
    'MRNA': 'Healthcare', 'BIIB': 'Healthcare', 'HUM': 'Healthcare', 'CI': 'Healthcare',
    'CVS': 'Healthcare', 'MCK': 'Healthcare', 'CAH': 'Healthcare', 'ABC': 'Healthcare',
    // Finance
    'JPM': 'Finance', 'BAC': 'Finance', 'WFC': 'Finance', 'GS': 'Finance',
    'MS': 'Finance', 'C': 'Finance', 'USB': 'Finance', 'PNC': 'Finance',
    'SCHW': 'Finance', 'BLK': 'Finance', 'AXP': 'Finance', 'V': 'Finance',
    'MA': 'Finance', 'PYPL': 'Finance', 'SQ': 'Finance', 'COIN': 'Finance',
    'KKR': 'Finance', 'APO': 'Finance', 'BX': 'Finance', 'KR': 'Finance',
    'TFC': 'Finance', 'COF': 'Finance', 'DFS': 'Finance', 'AIG': 'Finance',
    'MET': 'Finance', 'PRU': 'Finance', 'ALL': 'Finance', 'TRV': 'Finance',
    'HY': 'Finance', 'FIS': 'Finance', 'FISV': 'Finance', 'GPN': 'Finance',
    // Energy
    'XOM': 'Energy', 'CVX': 'Energy', 'COP': 'Energy', 'SLB': 'Energy',
    'EOG': 'Energy', 'PXD': 'Energy', 'MPC': 'Energy', 'VLO': 'Energy',
    'PSX': 'Energy', 'OXY': 'Energy', 'HAL': 'Energy', 'BKR': 'Energy',
    'KMI': 'Energy', 'WMB': 'Energy', 'OKE': 'Energy', 'ET': 'Energy',
    'DVN': 'Energy', 'FANG': 'Energy', 'HES': 'Energy', 'MRO': 'Energy',
    'APA': 'Energy', 'CTRA': 'Energy', 'EQT': 'Energy', 'AR': 'Energy',
    // Consumer
    'AMZN': 'Consumer', 'WMT': 'Consumer', 'HD': 'Consumer', 'COST': 'Consumer',
    'NKE': 'Consumer', 'SBUX': 'Consumer', 'MCD': 'Consumer', 'TGT': 'Consumer',
    'LOW': 'Consumer', 'TJX': 'Consumer', 'ROST': 'Consumer', 'DG': 'Consumer',
    'DLTR': 'Consumer', 'BBY': 'Consumer', 'EBAY': 'Consumer', 'ETSY': 'Consumer',
    'PG': 'Consumer', 'KO': 'Consumer', 'PEP': 'Consumer', 'PM': 'Consumer',
    'MO': 'Consumer', 'CL': 'Consumer', 'EL': 'Consumer', 'KMB': 'Consumer',
    'GIS': 'Consumer', 'K': 'Consumer', 'KHC': 'Consumer', 'MDLZ': 'Consumer',
    'HSY': 'Consumer', 'SJM': 'Consumer', 'CPB': 'Consumer', 'HRL': 'Consumer',
    'CBRL': 'Consumer', 'DRI': 'Consumer', 'CMG': 'Consumer', 'YUM': 'Consumer',
    'TSLA': 'Consumer', 'F': 'Consumer', 'GM': 'Consumer', 'RIVN': 'Consumer',
    // Industrial
    'CAT': 'Industrial', 'DE': 'Industrial', 'BA': 'Industrial', 'HON': 'Industrial',
    'UPS': 'Industrial', 'FDX': 'Industrial', 'UNP': 'Industrial', 'CSX': 'Industrial',
    'NSC': 'Industrial', 'LMT': 'Industrial', 'RTX': 'Industrial', 'NOC': 'Industrial',
    'GD': 'Industrial', 'GE': 'Industrial', 'MMM': 'Industrial', 'EMR': 'Industrial',
    'ETN': 'Industrial', 'ROK': 'Industrial', 'CMI': 'Industrial', 'PH': 'Industrial',
    // Telecom & Utilities
    'VZ': 'Telecom', 'T': 'Telecom', 'TMUS': 'Telecom', 'CMCSA': 'Telecom',
    'CHTR': 'Telecom', 'DIS': 'Telecom', 'NFLX': 'Telecom', 'WBD': 'Telecom',
    'NEE': 'Utilities', 'DUK': 'Utilities', 'SO': 'Utilities', 'D': 'Utilities',
    'AEP': 'Utilities', 'EXC': 'Utilities', 'SRE': 'Utilities', 'XEL': 'Utilities',
    // Real Estate
    'AMT': 'Real Estate', 'PLD': 'Real Estate', 'CCI': 'Real Estate', 'EQIX': 'Real Estate',
    'SPG': 'Real Estate', 'O': 'Real Estate', 'WELL': 'Real Estate', 'AVB': 'Real Estate',
    // Crypto-Related
    'COIN': 'Crypto', 'MSTR': 'Crypto', 'RIOT': 'Crypto', 'MARA': 'Crypto',
    'CLSK': 'Crypto', 'HUT': 'Crypto', 'BITF': 'Crypto', 'HIVE': 'Crypto',
    'IBIT': 'Crypto', 'GBTC': 'Crypto', 'FBTC': 'Crypto', 'ARKB': 'Crypto',
    'BITO': 'Crypto', 'ETHE': 'Crypto', 'BTCW': 'Crypto', 'HODL': 'Crypto',
    'SQ': 'Crypto', 'PYPL': 'Crypto', 'HOOD': 'Crypto', 'SI': 'Crypto',
  };

  // Crypto-related tickers for quick filter
  const cryptoTickers = [
    'COIN', 'MSTR', 'RIOT', 'MARA', 'CLSK', 'HUT', 'BITF', 'HIVE',  // Crypto companies & miners
    'IBIT', 'GBTC', 'FBTC', 'ARKB', 'BITO', 'ETHE', 'BTCW', 'HODL', // ETFs
    'SQ', 'PYPL', 'HOOD', 'SI',  // Crypto-friendly fintech
  ];

  const sectorColors = {
    'Technology': '#2563eb',
    'Healthcare': '#10b981',
    'Finance': '#f59e0b',
    'Energy': '#ef4444',
    'Consumer': '#8b5cf6',
    'Industrial': '#06b6d4',
    'Telecom': '#ec4899',
    'Utilities': '#84cc16',
    'Real Estate': '#f97316',
    'Crypto': '#f7931a',
    'Other': '#64748b',
  };

  // State for sector modal
  const [showSectorModal, setShowSectorModal] = useState(false);
  const [selectedSector, setSelectedSector] = useState(null);
  const [sectorTrades, setSectorTrades] = useState([]);

  // Calculate real sector breakdown from trades
  const calculateSectorData = () => {
    const sectorCounts = {};
    let totalMapped = 0;

    trades.forEach(trade => {
      const ticker = trade.ticker?.toUpperCase();
      const sector = sectorMapping[ticker] || 'Other';
      sectorCounts[sector] = (sectorCounts[sector] || 0) + 1;
      totalMapped++;
    });

    if (totalMapped === 0) {
      return [{ name: 'No Data', value: 100, color: '#64748b' }];
    }

    return Object.entries(sectorCounts)
      .map(([name, count]) => ({
        name,
        value: Math.round((count / totalMapped) * 100),
        count,
        color: sectorColors[name] || '#64748b',
      }))
      .sort((a, b) => b.value - a.value);
  };

  const sectorData = calculateSectorData();

  // Handle sector click - show trades for that sector
  const handleSectorClick = (data) => {
    const sectorName = data.name;
    if (sectorName === 'No Data') return;

    // Get all tickers for this sector
    const sectorTickers = Object.entries(sectorMapping)
      .filter(([ticker, sector]) => sector === sectorName)
      .map(([ticker]) => ticker);

    // Filter trades for this sector
    const filteredTrades = trades.filter(trade => {
      const ticker = trade.ticker?.toUpperCase();
      if (sectorName === 'Other') {
        return !sectorMapping[ticker];
      }
      return sectorTickers.includes(ticker);
    });

    setSelectedSector(sectorName);
    setSectorTrades(filteredTrades);
    setShowSectorModal(true);
  };

  const buySellTrendData = [
    { month: 'Aug', buys: 45, sells: 12 },
    { month: 'Sep', buys: 52, sells: 15 },
    { month: 'Oct', buys: 48, sells: 18 },
    { month: 'Nov', buys: 60, sells: 10 },
    { month: 'Dec', buys: 65, sells: 8 },
  ];

  const tradingTips = [
    {
      title: "Follow the Smart Money",
      content: "Congressional trades are public information. When multiple politicians invest in the same sector, it often indicates insider knowledge of upcoming policies.",
      icon: "💡"
    },
    {
      title: "Diversification is Key",
      content: "Never put all your capital in one stock. Spread your investments across different sectors to minimize risk.",
      icon: "🎯"
    },
    {
      title: "Timing Matters",
      content: "Congressional trades are reported with a delay. Factor in the filing date vs. transaction date when making decisions.",
      icon: "⏰"
    },
    {
      title: "Volume Tells a Story",
      content: "Large purchase amounts ($1M+) often signal stronger conviction. Pay attention to the transaction size.",
      icon: "📊"
    },
  ];

  const [currentTipIndex, setCurrentTipIndex] = useState(0);

  useEffect(() => {
    const tipInterval = setInterval(() => {
      setCurrentTipIndex((prev) => (prev + 1) % tradingTips.length);
    }, 10000); // Rotate tips every 10 seconds
    
    return () => clearInterval(tipInterval);
  }, []);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [statsData, tradesData, stocksData, politiciansData, allPoliticiansData] = await Promise.all([
        tradesAPI.getStatistics(),
        tradesAPI.getTrades({ limit: 50 }),
        tradesAPI.getTrendingStocks(),
        tradesAPI.getPoliticians(10),
        tradesAPI.getPoliticians(200),
      ]);

      setStatistics(statsData);
      setTrades(tradesData.trades);
      setTrendingStocks(stocksData.stocks);
      setTopPoliticians(politiciansData.politicians);
      setAllPoliticians(allPoliticiansData.politicians);
      
      // Extract unique tickers from trending stocks
      const tickers = stocksData.stocks.map(stock => stock.ticker);
      setAllTickers(tickers);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = async (filterName, value) => {
    try {
      const filters = {};
      
      // Update the appropriate filter state
      if (filterName === 'ticker') {
        setFilterTicker(value);
        if (value) filters.ticker = value;
      } else if (filterTicker) {
        filters.ticker = filterTicker;
      }
      
      if (filterName === 'politician') {
        setFilterPolitician(value);
        // Extract just the name without state for API call
        const politicianName = value.split(' - ')[0];
        if (politicianName) filters.politician = politicianName;
      } else if (filterPolitician) {
        const politicianName = filterPolitician.split(' - ')[0];
        if (politicianName) filters.politician = politicianName;
      }
      
      if (filterName === 'party') {
        setFilterParty(value);
        if (value) filters.party = value;
      } else if (filterParty) {
        filters.party = filterParty;
      }
      
      if (filterName === 'type') {
        setFilterType(value);
        if (value) filters.transaction_type = value;
      } else if (filterType) {
        filters.transaction_type = filterType;
      }

      const tradesData = await tradesAPI.getTrades(filters);
      setTrades(tradesData.trades);
      
      if (value) {
        toast.success('Filter applied');
      }
    } catch (error) {
      toast.error('Failed to apply filter');
    }
  };

  const clearFilters = () => {
    setFilterTicker('');
    setFilterPolitician('');
    setFilterType('');
    setFilterParty('');
    setFilterCrypto(false);
    fetchDashboardData();
    toast.success('Filters cleared');
  };

  // Apply crypto filter to displayed trades
  const displayedTrades = filterCrypto 
    ? trades.filter(trade => cryptoTickers.includes(trade.ticker?.toUpperCase()))
    : trades;

  // Toggle crypto filter
  const toggleCryptoFilter = () => {
    setFilterCrypto(!filterCrypto);
    if (!filterCrypto) {
      toast.success('Showing crypto-related trades');
    } else {
      toast.success('Showing all trades');
    }
  };

  const handleStatClick = async (statType) => {
    try {
      let filters = {};
      
      switch(statType) {
        case 'total':
          // Show all trades
          clearFilters();
          toast.success('Showing all trades');
          return;
        case '24h':
          // Show trades from last 24 hours
          const tradesData = await tradesAPI.getTrades({ limit: 100 });
          const now = new Date();
          const yesterday = new Date(now.getTime() - 24 * 60 * 60 * 1000);
          const recentTrades = tradesData.trades.filter(trade => {
            const tradeDate = new Date(trade.transaction_date);
            return tradeDate >= yesterday;
          });
          setTrades(recentTrades);
          toast.success('Showing 24H activity');
          break;
        case 'buys':
          filters.transaction_type = 'buy';
          setFilterType('buy');
          const buyData = await tradesAPI.getTrades(filters);
          setTrades(buyData.trades);
          toast.success('Showing buy transactions');
          break;
        case 'sells':
          filters.transaction_type = 'sell';
          setFilterType('sell');
          const sellData = await tradesAPI.getTrades(filters);
          setTrades(sellData.trades);
          toast.success('Showing sell transactions');
          break;
      }
    } catch (error) {
      toast.error('Failed to filter data');
    }
  };

  const handleNewsSearch = () => {
    if (!newsSearch.trim()) {
      toast.error('Please enter a search term');
      return;
    }
    const searchUrl = `https://news.google.com/search?q=${encodeURIComponent(newsSearch + ' stock trading')}`;
    window.open(searchUrl, '_blank');
    toast.success(`Searching news for: ${newsSearch}`);
  };

  const handlePlatformSelect = (url) => {
    if (url) {
      window.open(url, '_blank');
      toast.success('Opening trading platform...');
    }
  };

  const handleNewsSelect = (url) => {
    if (url) {
      window.open(url, '_blank');
      toast.success('Opening news outlet...');
    }
  };

  const handleTradeClick = (trade, action) => {
    setSelectedTrade({ ...trade, action });
    setShowTradeModal(true);
  };

  const executeTrade = (platform) => {
    const ticker = selectedTrade.ticker;
    const action = selectedTrade.action;
    
    let tradeUrl = '';
    switch(platform) {
      case 'webull':
        tradeUrl = `https://www.webull.com/quote/${ticker}`;
        break;
      case 'tdameritrade':
        tradeUrl = `https://invest.tdameritrade.com/trade/stock/${ticker}`;
        break;
      case 'etrade':
        tradeUrl = `https://us.etrade.com/trade/${ticker}`;
        break;
      case 'forex':
        tradeUrl = `https://www.forex.com/en-us/trading-platforms/`;
        break;
      default:
        tradeUrl = `https://www.google.com/search?q=${ticker}+stock+${action}`;
    }
    
    window.open(tradeUrl, '_blank');
    toast.success(`Opening ${action.toUpperCase()} order for ${ticker}...`);
    setShowTradeModal(false);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50" data-testid="dashboard-loading">
        <div className="text-center">
          <Activity className="w-12 h-12 text-blue-900 animate-pulse mx-auto mb-4" />
          <p className="font-mono text-slate-600 uppercase tracking-wider">Loading Intelligence...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50" data-testid="dashboard">
      <div className="container mx-auto px-6 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl md:text-5xl font-black font-primary uppercase tracking-tight text-slate-900 mb-2">
            Trading Intelligence
          </h1>
          <p className="font-mono text-sm text-slate-500 uppercase tracking-wider">Live Congressional Activity</p>
        </div>

        {/* Statistics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-white p-6 border-l-4 border-blue-900 shadow-sm"
            data-testid="stat-total-trades"
          >
            <div className="flex items-center justify-between mb-2">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500">Total Trades</p>
              <Activity className="w-5 h-5 text-blue-900" />
            </div>
            <button
              onClick={() => handleStatClick('total')}
              className="text-3xl font-bold font-mono text-blue-900 hover:text-blue-700 transition-colors cursor-pointer underline decoration-2 underline-offset-4"
            >
              {statistics?.total_trades || 0}
            </button>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-white p-6 border-l-4 border-blue-600 shadow-sm"
            data-testid="stat-recent-trades"
          >
            <div className="flex items-center justify-between mb-2">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500">24H Activity</p>
              <TrendingUp className="w-5 h-5 text-blue-600" />
            </div>
            <button
              onClick={() => handleStatClick('24h')}
              className="text-3xl font-bold font-mono text-blue-600 hover:text-blue-500 transition-colors cursor-pointer underline decoration-2 underline-offset-4"
            >
              {statistics?.recent_trades_24h || 0}
            </button>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="bg-white p-6 border-l-4 border-green-600 shadow-sm"
            data-testid="stat-buy-count"
          >
            <div className="flex items-center justify-between mb-2">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500">Buys</p>
              <ArrowUpRight className="w-5 h-5 text-green-600" />
            </div>
            <button
              onClick={() => handleStatClick('buys')}
              className="text-3xl font-bold font-mono text-green-600 hover:text-green-500 transition-colors cursor-pointer underline decoration-2 underline-offset-4"
            >
              {statistics?.buy_count || 0}
            </button>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-white p-6 border-l-4 border-red-600 shadow-sm"
            data-testid="stat-sell-count"
          >
            <div className="flex items-center justify-between mb-2">
              <p className="font-mono text-xs uppercase tracking-wider text-slate-500">Sells</p>
              <TrendingDown className="w-5 h-5 text-red-600" />
            </div>
            <button
              onClick={() => handleStatClick('sells')}
              className="text-3xl font-bold font-mono text-red-600 hover:text-red-500 transition-colors cursor-pointer underline decoration-2 underline-offset-4"
            >
              {statistics?.sell_count || 0}
            </button>
          </motion.div>
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Trades Feed */}
          <div className="lg:col-span-2">
            <div className="bg-white border border-slate-200 mb-6">
              <div className="border-b border-slate-200 p-6">
                <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900 mb-4">Live Trades</h2>
                
                {/* Filters */}
                <div className="grid grid-cols-1 md:grid-cols-5 gap-3" data-testid="trade-filters">
                  <select
                    value={filterTicker}
                    onChange={(e) => handleFilterChange('ticker', e.target.value)}
                    className="input-field"
                    data-testid="filter-ticker-select"
                  >
                    <option value="">All Tickers</option>
                    {allTickers.map((ticker, index) => (
                      <option key={index} value={ticker}>{ticker}</option>
                    ))}
                  </select>
                  <select
                    value={filterPolitician}
                    onChange={(e) => handleFilterChange('politician', e.target.value)}
                    className="input-field"
                    data-testid="filter-politician-select"
                  >
                    <option value="">All Politicians</option>
                    {politicianOptions.map((politician, index) => (
                      <option key={index} value={politician}>{politician}</option>
                    ))}
                  </select>
                  <select
                    value={filterParty}
                    onChange={(e) => handleFilterChange('party', e.target.value)}
                    className="input-field"
                    data-testid="filter-party-select"
                  >
                    <option value="">All Parties</option>
                    <option value="Republican">Republican</option>
                    <option value="Democrat">Democrat</option>
                  </select>
                  <select
                    value={filterType}
                    onChange={(e) => handleFilterChange('type', e.target.value)}
                    className="input-field"
                    data-testid="filter-type-select"
                  >
                    <option value="">All Types</option>
                    <option value="buy">Buy</option>
                    <option value="sell">Sell</option>
                  </select>
                  <button 
                    onClick={toggleCryptoFilter} 
                    className={`w-full py-2 px-4 font-bold text-sm transition-colors flex items-center justify-center gap-2 ${
                      filterCrypto 
                        ? 'bg-orange-500 text-white hover:bg-orange-600' 
                        : 'bg-slate-100 text-slate-700 hover:bg-orange-100 hover:text-orange-700'
                    }`}
                    data-testid="crypto-filter-button"
                  >
                    <span>🪙</span>
                    {filterCrypto ? 'Crypto Filter ON' : 'Crypto-Related'}
                  </button>
                  <button onClick={clearFilters} className="btn-secondary w-full" data-testid="clear-filter-button">
                    Clear Filters
                  </button>
                </div>
              </div>

              <div className="max-h-[600px] overflow-y-auto" data-testid="trades-list">
                {displayedTrades.length === 0 ? (
                  <div className="p-8 text-center text-slate-500">
                    <p className="font-mono">{filterCrypto ? 'No crypto-related trades found' : 'No trades found'}</p>
                  </div>
                ) : (
                  displayedTrades.map((trade, index) => (
                    <div
                      key={index}
                      className="border-b border-slate-100 p-4 hover:bg-slate-50 transition-colors"
                      data-testid={`trade-item-${index}`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex items-center gap-3 flex-1">
                          <img 
                            src={`https://ui-avatars.com/api/?name=${encodeURIComponent(trade.politician_name)}&size=48&background=1E3A8A&color=fff&bold=true`}
                            alt={trade.politician_name}
                            className="w-12 h-12 rounded-full border-2 border-slate-200"
                          />
                          <div>
                            <Link
                              to={`/politician/${encodeURIComponent(trade.politician_name)}`}
                              className="font-bold text-slate-900 hover:text-blue-900 transition-colors"
                              data-testid={`trade-politician-link-${index}`}
                            >
                              {trade.politician_name}
                            </Link>
                            <p className="text-sm text-slate-500 font-mono">{trade.politician_party}</p>
                          </div>
                        </div>
                        <div className="text-right">
                          <a
                            href={`https://finance.yahoo.com/quote/${trade.ticker}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="font-mono font-bold text-blue-900 hover:text-blue-700 underline decoration-2 transition-colors"
                            data-testid={`trade-ticker-link-${index}`}
                          >
                            {trade.ticker}
                          </a>
                          <p className="text-sm text-slate-500">{trade.company_name}</p>
                        </div>
                      </div>
                      <div className="flex items-center justify-between mt-3 ml-15">
                        <button
                          onClick={() => handleTradeClick(trade, trade.transaction_type)}
                          className={`px-3 py-1 text-xs font-bold font-mono uppercase cursor-pointer transition-all hover:scale-105 ${
                            trade.transaction_type === 'buy'
                              ? 'bg-blue-100 text-blue-900 hover:bg-blue-200'
                              : 'bg-red-100 text-red-900 hover:bg-red-200'
                          }`}
                          data-testid={`trade-type-${index}`}
                        >
                          {trade.transaction_type}
                        </button>
                        <div className="text-right">
                          <p className="text-sm font-mono text-slate-600">{trade.amount}</p>
                          <p className="text-xs text-slate-400 font-mono">{trade.transaction_date}</p>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* Congressional Trading Insights */}
            <div className="bg-white border border-slate-200 mt-6" data-testid="trading-insights-section">
              <div className="border-b border-slate-200 p-6">
                <div className="flex items-center gap-2">
                  <BarChart3 className="w-5 h-5 text-blue-900" />
                  <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">Congressional Trading Insights</h2>
                </div>
                <p className="text-sm font-mono text-slate-500 mt-1">Analyze patterns and trends</p>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 p-6">
                {/* Sector Breakdown */}
                <div>
                  <h3 className="font-black font-primary uppercase text-slate-900 mb-4 flex items-center gap-2">
                    <PieChart className="w-4 h-4" />
                    Sector Breakdown
                  </h3>
                  <ResponsiveContainer width="100%" height={250}>
                    <RechartsPie>
                      <Pie
                        data={sectorData}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                        onClick={handleSectorClick}
                        style={{ cursor: 'pointer' }}
                      >
                        {sectorData.map((entry, index) => (
                          <Cell 
                            key={`cell-${index}`} 
                            fill={entry.color}
                            className="hover:opacity-80 transition-opacity cursor-pointer"
                          />
                        ))}
                      </Pie>
                      <Tooltip 
                        content={({ active, payload }) => {
                          if (active && payload && payload.length) {
                            const data = payload[0].payload;
                            return (
                              <div className="bg-white border border-slate-200 p-3 shadow-lg">
                                <p className="font-bold text-slate-900">{data.name}</p>
                                <p className="text-sm text-slate-600">{data.count || data.value} trades ({data.value}%)</p>
                                <p className="text-xs text-blue-600 mt-1">Click to view trades →</p>
                              </div>
                            );
                          }
                          return null;
                        }}
                      />
                    </RechartsPie>
                  </ResponsiveContainer>
                  <p className="text-xs text-slate-500 text-center mt-2">Click any sector to view trades</p>
                </div>

                {/* Buy/Sell Trend */}
                <div>
                  <h3 className="font-black font-primary uppercase text-slate-900 mb-4 flex items-center gap-2">
                    <LineChart className="w-4 h-4" />
                    Buy/Sell Ratio Trends
                  </h3>
                  <ResponsiveContainer width="100%" height={250}>
                    <BarChart data={buySellTrendData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="month" />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="buys" fill="#2563eb" name="Buys" />
                      <Bar dataKey="sells" fill="#ef4444" name="Sells" />
                    </BarChart>
                  </ResponsiveContainer>
                  <p className="text-xs text-slate-500 text-center mt-2">Congressional sentiment over time</p>
                </div>
              </div>

              {/* Most Copied Trades */}
              <div className="border-t border-slate-200 p-6">
                <h3 className="font-black font-primary uppercase text-slate-900 mb-4">Top Congressional Picks This Month</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {[
                    { ticker: 'NVDA', politician: 'Nancy Pelosi', return: '+23%', color: 'text-green-600' },
                    { ticker: 'MSFT', politician: 'Rick Scott', return: '+18%', color: 'text-green-600' },
                    { ticker: 'GOOGL', politician: 'Tommy Tuberville', return: '+15%', color: 'text-green-600' },
                  ].map((pick, index) => (
                    <div key={index} className="border border-slate-200 p-4 hover:border-blue-900 transition-colors">
                      <div className="flex items-center justify-between mb-2">
                        <a
                          href={`https://finance.yahoo.com/quote/${pick.ticker}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="font-mono font-bold text-blue-900 hover:text-blue-700 underline text-lg"
                        >
                          {pick.ticker}
                        </a>
                        <span className={`font-bold ${pick.color}`}>{pick.return}</span>
                      </div>
                      <p className="text-sm text-slate-600">{pick.politician}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Market Overview Widget */}
            <div className="bg-white border border-slate-200 mt-6" data-testid="market-overview-section">
              <div className="border-b border-slate-200 p-6">
                <div className="flex items-center gap-2">
                  <TrendingUpIcon className="w-5 h-5 text-blue-900" />
                  <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-slate-900">Market Overview</h2>
                </div>
                <p className="text-sm font-mono text-slate-500 mt-1">Real-time market indicators</p>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 p-6">
                {/* Major Indices */}
                <div className="col-span-2">
                  <h3 className="font-black font-primary uppercase text-slate-900 mb-4">Major Indices</h3>
                  <div className="grid grid-cols-3 gap-4">
                    {[
                      { name: 'S&P 500', value: '4,783.45', change: '+0.82%', color: 'text-green-600', url: 'https://www.google.com/finance/quote/.INX:INDEXSP' },
                      { name: 'Dow Jones', value: '37,545.33', change: '+1.20%', color: 'text-green-600', url: 'https://www.google.com/finance/quote/.DJI:INDEXDJX' },
                      { name: 'NASDAQ', value: '15,074.57', change: '+0.95%', color: 'text-green-600', url: 'https://www.google.com/finance/quote/.IXIC:INDEXNASDAQ' },
                    ].map((index, i) => (
                      <a 
                        key={i} 
                        href={index.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="border border-slate-200 p-4 hover:border-blue-500 hover:bg-blue-50 transition-all cursor-pointer group block"
                        data-testid={`index-card-${i}`}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <p className="text-xs font-mono uppercase text-slate-500 group-hover:text-blue-600">{index.name}</p>
                          <ExternalLink className="w-3 h-3 text-slate-400 opacity-0 group-hover:opacity-100 transition-opacity" />
                        </div>
                        <p className="text-lg font-bold font-mono text-slate-900 group-hover:text-blue-900">{index.value}</p>
                        <p className={`text-sm font-bold ${index.color}`}>{index.change}</p>
                      </a>
                    ))}
                  </div>
                </div>

                {/* Market Sentiment */}
                <div>
                  <h3 className="font-black font-primary uppercase text-slate-900 mb-4">Market Sentiment</h3>
                  <div className="space-y-4">
                    <a 
                      href="https://edition.cnn.com/markets/fear-and-greed"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="border border-slate-200 p-4 hover:border-blue-500 hover:bg-blue-50 transition-all cursor-pointer group block"
                      data-testid="fear-greed-card"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <p className="text-xs font-mono uppercase text-slate-500 group-hover:text-blue-600">Fear & Greed Index</p>
                        <ExternalLink className="w-3 h-3 text-slate-400 opacity-0 group-hover:opacity-100 transition-opacity" />
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-2xl font-bold text-green-600">68</span>
                        <span className="text-sm font-bold text-green-600">GREED</span>
                      </div>
                      <div className="w-full bg-slate-200 h-2 mt-2">
                        <div className="bg-green-600 h-2" style={{ width: '68%' }}></div>
                      </div>
                    </a>
                    <a 
                      href="https://www.google.com/finance/quote/VIX:INDEXCBOE"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="border border-slate-200 p-4 hover:border-blue-500 hover:bg-blue-50 transition-all cursor-pointer group block"
                      data-testid="vix-card"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <p className="text-xs font-mono uppercase text-slate-500 group-hover:text-blue-600">VIX (Volatility)</p>
                        <ExternalLink className="w-3 h-3 text-slate-400 opacity-0 group-hover:opacity-100 transition-opacity" />
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-2xl font-bold text-blue-600">13.2</span>
                        <span className="text-sm font-bold text-blue-600">LOW</span>
                      </div>
                    </a>
                  </div>
                </div>
              </div>
            </div>

            {/* Trading Education */}
            <div className="bg-white border-2 border-blue-200 shadow-[0_0_15px_rgba(37,99,235,0.15)] mt-6" data-testid="trading-education-section">
              <div className="border-b border-blue-100 p-6">
                <div className="flex items-center gap-2">
                  <Brain className="w-5 h-5 text-blue-900" />
                  <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-blue-900">Trading Education</h2>
                </div>
                <p className="text-sm font-mono text-slate-500 mt-1">Learn while you trade</p>
              </div>
              
              <div className="p-6">
                {/* Daily Trading Tip */}
                <motion.div
                  key={currentTipIndex}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.5 }}
                  className="bg-blue-50 border border-blue-200 p-6 mb-6"
                >
                  <div className="flex items-start gap-4">
                    <span className="text-4xl">{tradingTips[currentTipIndex].icon}</span>
                    <div className="flex-1">
                      <h3 className="font-black font-primary text-xl text-blue-900 mb-2">{tradingTips[currentTipIndex].title}</h3>
                      <p className="text-slate-700 leading-relaxed">{tradingTips[currentTipIndex].content}</p>
                    </div>
                  </div>
                  <div className="flex justify-center gap-2 mt-4">
                    {tradingTips.map((_, index) => (
                      <button
                        key={index}
                        onClick={() => setCurrentTipIndex(index)}
                        className={`w-2 h-2 rounded-full transition-all ${
                          index === currentTipIndex ? 'bg-blue-600 w-8' : 'bg-blue-300'
                        }`}
                      />
                    ))}
                  </div>
                </motion.div>

                {/* Key Trading Terms */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <a 
                    href="https://www.investopedia.com/terms/b/bullmarket.asp" 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="bg-blue-50 border border-blue-200 p-4 hover:bg-blue-100 hover:border-blue-300 transition-colors group"
                  >
                    <h4 className="font-bold text-blue-900 mb-2 flex items-center gap-2">
                      <BookOpen className="w-4 h-4" />
                      Bull Market
                      <ExternalLink className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                    </h4>
                    <p className="text-sm text-slate-600">Extended period of rising stock prices, typically 20%+ above recent lows.</p>
                    <span className="text-xs text-blue-600 mt-2 inline-block">Learn more →</span>
                  </a>
                  <a 
                    href="https://www.investopedia.com/terms/b/bearmarket.asp" 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="bg-blue-50 border border-blue-200 p-4 hover:bg-blue-100 hover:border-blue-300 transition-colors group"
                  >
                    <h4 className="font-bold text-blue-900 mb-2 flex items-center gap-2">
                      <BookOpen className="w-4 h-4" />
                      Bear Market
                      <ExternalLink className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                    </h4>
                    <p className="text-sm text-slate-600">Declining market with prices falling 20%+ from recent highs.</p>
                    <span className="text-xs text-blue-600 mt-2 inline-block">Learn more →</span>
                  </a>
                  <a 
                    href="https://www.investopedia.com/terms/d/daytrader.asp" 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="bg-blue-50 border border-blue-200 p-4 hover:bg-blue-100 hover:border-blue-300 transition-colors group"
                  >
                    <h4 className="font-bold text-blue-900 mb-2 flex items-center gap-2">
                      <BookOpen className="w-4 h-4" />
                      Day Trading
                      <ExternalLink className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                    </h4>
                    <p className="text-sm text-slate-600">Buying and selling securities within the same trading day.</p>
                    <span className="text-xs text-blue-600 mt-2 inline-block">Learn more →</span>
                  </a>
                  <a 
                    href="https://www.investopedia.com/terms/s/stop-lossorder.asp" 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="bg-blue-50 border border-blue-200 p-4 hover:bg-blue-100 hover:border-blue-300 transition-colors group"
                  >
                    <h4 className="font-bold text-blue-900 mb-2 flex items-center gap-2">
                      <BookOpen className="w-4 h-4" />
                      Stop Loss
                      <ExternalLink className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                    </h4>
                    <p className="text-sm text-slate-600">Order to sell a security when it reaches a certain price to limit losses.</p>
                    <span className="text-xs text-blue-600 mt-2 inline-block">Learn more →</span>
                  </a>
                </div>
              </div>
            </div>

            {/* Colleagues & Chat Section */}
            <div className="mt-6">
              <ColleaguesChat />
            </div>

            {/* Feedback Section */}
            <div className="bg-white border-2 border-blue-200 shadow-[0_0_15px_rgba(37,99,235,0.15)] mt-6" data-testid="feedback-section">
              <div className="border-b border-blue-100 p-3">
                <div className="flex items-center gap-2">
                  <MessageSquare className="w-4 h-4 text-blue-900" />
                  <h2 className="text-lg font-black font-primary uppercase tracking-tight text-blue-900">Feedback</h2>
                </div>
              </div>
              
              <form onSubmit={handleFeedbackSubmit} className="p-3">
                <div className="space-y-2">
                  <textarea
                    value={feedbackText}
                    onChange={(e) => setFeedbackText(e.target.value)}
                    placeholder="Share your ideas, suggestions, or report issues..."
                    className="w-full p-2 border border-slate-200 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none resize-none text-sm"
                    rows={2}
                    data-testid="feedback-textarea"
                  />
                  <button
                    type="submit"
                    disabled={feedbackSubmitting || !feedbackText.trim()}
                    className="w-full bg-blue-900 hover:bg-blue-800 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-bold py-2 px-4 text-sm transition-colors flex items-center justify-center gap-2"
                    data-testid="feedback-submit"
                  >
                    {feedbackSubmitting ? (
                      <>
                        <span className="animate-spin">⏳</span>
                        Sending...
                      </>
                    ) : (
                      <>
                        <Send className="w-3 h-3" />
                        Send Feedback
                      </>
                    )}
                  </button>
                </div>
              </form>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Trading Platforms */}
            <div className="bg-white border border-slate-200" data-testid="trading-platforms-section">
              <div className="border-b border-slate-200 p-6">
                <h3 className="text-xl font-black font-primary uppercase tracking-tight text-slate-900">Trading Platforms</h3>
                <p className="text-xs font-mono text-slate-500 mt-1">Execute Your Trades</p>
              </div>
              <div className="p-4 space-y-3">
                <select
                  onChange={(e) => handlePlatformSelect(e.target.value)}
                  className="input-field w-full"
                  defaultValue=""
                  data-testid="trading-platform-select"
                >
                  <option value="" disabled>Select a stock platform...</option>
                  {tradingPlatforms.map((platform, index) => (
                    <option key={index} value={platform.url}>
                      {platform.name} - {platform.description}
                    </option>
                  ))}
                </select>
                <select
                  onChange={(e) => handlePlatformSelect(e.target.value)}
                  className="input-field w-full"
                  defaultValue=""
                  data-testid="crypto-platform-select"
                >
                  <option value="" disabled>Select a crypto platform...</option>
                  {cryptoPlatforms.map((platform, index) => (
                    <option key={index} value={platform.url}>
                      {platform.name} - {platform.description}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* News Search */}
            <div className="bg-white border border-slate-200" data-testid="news-search-section">
              <div className="border-b border-slate-200 p-6">
                <h3 className="text-xl font-black font-primary uppercase tracking-tight text-slate-900">News Search</h3>
                <p className="text-xs font-mono text-slate-500 mt-1">Research Trade Topics</p>
              </div>
              <div className="p-4">
                <div className="flex gap-2">
                  <input
                    type="text"
                    placeholder="Search news..."
                    value={newsSearch}
                    onChange={(e) => setNewsSearch(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleNewsSearch()}
                    className="input-field flex-1"
                    data-testid="news-search-input"
                  />
                  <button
                    onClick={handleNewsSearch}
                    className="btn-primary"
                    data-testid="news-search-button"
                  >
                    <Search className="w-4 h-4" />
                  </button>
                </div>
                <p className="text-xs text-slate-500 mt-2 font-mono">Search Google News for market insights</p>
              </div>
            </div>

            {/* News Outlets */}
            <div className="bg-white border border-slate-200" data-testid="news-outlets-section">
              <div className="border-b border-slate-200 p-6">
                <div className="flex items-center gap-2">
                  <Newspaper className="w-5 h-5 text-blue-900" />
                  <h3 className="text-xl font-black font-primary uppercase tracking-tight text-slate-900">News</h3>
                </div>
                <p className="text-xs font-mono text-slate-500 mt-1">Financial & General News</p>
              </div>
              <div className="p-4">
                <select
                  onChange={(e) => handleNewsSelect(e.target.value)}
                  className="input-field w-full"
                  defaultValue=""
                  data-testid="news-outlet-select"
                >
                  <option value="" disabled>Select a news outlet...</option>
                  {newsOutlets.map((outlet, index) => (
                    <option key={index} value={outlet.url}>
                      {outlet.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Trending Stocks */}
            <div className="bg-white border border-slate-200" data-testid="trending-stocks-section">
              <div className="border-b border-slate-200 p-6">
                <h3 className="text-xl font-black font-primary uppercase tracking-tight text-slate-900">Trending Stocks</h3>
                <p className="text-xs font-mono text-slate-500 mt-1">Most Traded by Congress</p>
              </div>
              <div className="p-4">
                {trendingStocks.slice(0, 10).map((stock, index) => (
                  <div
                    key={index}
                    className="block border-b border-slate-100 py-3 hover:bg-slate-50 transition-colors"
                    data-testid={`trending-stock-${index}`}
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <a
                          href={`https://finance.yahoo.com/quote/${stock.ticker}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="font-mono font-bold text-blue-900 hover:text-blue-700 underline decoration-2 transition-colors"
                        >
                          {stock.ticker}
                        </a>
                        <p className="text-xs text-slate-500 truncate mt-1">{stock.company_name}</p>
                      </div>
                      <div className="text-right">
                        <p className="font-mono font-bold text-sm text-slate-900">{stock.total_trades}</p>
                        <p className="text-xs text-slate-500">trades</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Top Politicians */}
            <div className="bg-white border border-slate-200" data-testid="top-politicians-section">
              <div className="border-b border-slate-200 p-6">
                <h3 className="text-xl font-black font-primary uppercase tracking-tight text-slate-900">Most Active</h3>
                <p className="text-xs font-mono text-slate-500 mt-1">Top Trading Politicians</p>
              </div>
              <div className="p-4">
                {topPoliticians.map((politician, index) => (
                  <Link
                    key={index}
                    to={`/politician/${encodeURIComponent(politician.name)}`}
                    className="block border-b border-slate-100 py-3 hover:bg-slate-50 transition-colors"
                    data-testid={`top-politician-${index}`}
                  >
                    <div className="flex items-center gap-3">
                      <img 
                        src={`https://ui-avatars.com/api/?name=${encodeURIComponent(politician.name)}&size=40&background=1E3A8A&color=fff&bold=true`}
                        alt={politician.name}
                        className="w-10 h-10 rounded-full border-2 border-slate-200"
                      />
                      <div className="flex-1">
                        <p className="font-bold text-slate-900 text-sm">{politician.name}</p>
                        <p className="text-xs text-slate-500 font-mono">{politician.party}</p>
                      </div>
                      <div className="text-right">
                        <p className="font-mono font-bold text-sm text-slate-900">{politician.total_trades}</p>
                        <p className="text-xs text-slate-500">trades</p>
                      </div>
                    </div>
                  </Link>
                ))}
              </div>
            </div>

            {/* Live Ticker */}
            <div 
              className="bg-white border border-slate-200 cursor-pointer hover:border-blue-500 transition-colors group"
              onClick={() => setShowTickerModal(true)}
              data-testid="live-ticker-section"
            >
              <div className="border-b border-slate-200 p-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="relative flex h-3 w-3">
                      <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                      <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
                    </span>
                    <h3 className="text-lg font-black font-primary uppercase tracking-tight text-slate-900">Live Ticker</h3>
                  </div>
                  <span className="text-xs text-blue-600 opacity-0 group-hover:opacity-100 transition-opacity">Click to expand →</span>
                </div>
              </div>
              <div className="p-3 overflow-hidden">
                <div className="flex animate-scroll-left">
                  {trendingStocks.slice(0, 10).concat(trendingStocks.slice(0, 10)).map((stock, index) => (
                    <div key={index} className="flex items-center gap-2 px-3 whitespace-nowrap">
                      <span className="font-mono font-bold text-sm text-blue-900">{stock.ticker}</span>
                      <span className={`text-xs font-bold ${index % 2 === 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {index % 2 === 0 ? '▲' : '▼'} {stock.total_trades}
                      </span>
                      <span className="text-slate-300">|</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Podcasts */}
            <div className="bg-white border border-slate-200" data-testid="podcasts-section">
              <div className="border-b border-slate-200 p-6">
                <div className="flex items-center gap-2">
                  <span className="text-2xl">🎙️</span>
                  <h3 className="text-xl font-black font-primary uppercase tracking-tight text-slate-900">Podcasts</h3>
                </div>
                <p className="text-xs font-mono text-slate-500 mt-1">Financial Advice & Insights</p>
              </div>
              
              {/* Podcast Search */}
              <div className="p-3 border-b border-slate-100 bg-slate-50">
                <form 
                  onSubmit={(e) => {
                    e.preventDefault();
                    const searchInput = e.target.elements.podcastSearch.value.trim();
                    if (searchInput) {
                      window.open(`https://open.spotify.com/search/${encodeURIComponent(searchInput + ' podcast')}/podcasts`, '_blank');
                    }
                  }}
                  className="flex gap-2"
                >
                  <input
                    type="text"
                    name="podcastSearch"
                    placeholder="Search for any podcast..."
                    className="flex-1 px-3 py-1.5 text-sm border border-slate-200 rounded focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
                    data-testid="podcast-search-input"
                  />
                  <button
                    type="submit"
                    className="px-3 py-1.5 bg-green-600 hover:bg-green-700 text-white text-sm font-bold rounded transition-colors flex items-center gap-1"
                    data-testid="podcast-search-btn"
                  >
                    <Search className="w-3 h-3" />
                    <span className="hidden sm:inline">Search</span>
                  </button>
                </form>
                <p className="text-xs text-slate-400 mt-1.5">Search opens in Spotify</p>
              </div>
              
              <div className="p-4 max-h-96 overflow-y-auto">
                {financialPodcasts.map((podcast, index) => (
                  <a
                    key={index}
                    href={podcast.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="block border-b border-slate-100 py-3 hover:bg-slate-50 transition-colors group"
                    data-testid={`podcast-${index}`}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <p className="font-bold text-sm text-slate-900 group-hover:text-blue-900 transition-colors">{podcast.name}</p>
                        <p className="text-xs text-slate-600 mt-1">{podcast.host}</p>
                        <p className="text-xs text-slate-500 font-mono mt-1">{podcast.topic}</p>
                      </div>
                      <ExternalLink className="w-3 h-3 text-slate-400 group-hover:text-blue-900 flex-shrink-0 mt-1" />
                    </div>
                  </a>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Trade Execution Modal */}
      {showTradeModal && selectedTrade && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setShowTradeModal(false)}>
          <div className="bg-white border-2 border-slate-200 p-8 max-w-2xl w-full mx-4" onClick={(e) => e.stopPropagation()} data-testid="trade-modal">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-3xl font-black font-primary uppercase tracking-tight text-slate-900">
                  Execute Trade
                </h2>
                <p className="text-sm font-mono text-slate-500 mt-1">
                  {selectedTrade.action === 'buy' ? 'Buy' : 'Sell'} {selectedTrade.ticker} - {selectedTrade.company_name}
                </p>
              </div>
              <button
                onClick={() => setShowTradeModal(false)}
                className="text-slate-400 hover:text-slate-900"
                data-testid="close-trade-modal"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            <div className="mb-6 p-4 bg-blue-50 border border-blue-200">
              <p className="font-bold text-sm text-slate-900 mb-2">Congressional Trade Details:</p>
              <p className="text-sm text-slate-600">
                <strong>{selectedTrade.politician_name}</strong> ({selectedTrade.politician_party}) 
                {selectedTrade.action === 'buy' ? ' bought' : ' sold'} <strong>{selectedTrade.ticker}</strong>
              </p>
              <p className="text-xs text-slate-500 mt-1 font-mono">
                Amount: {selectedTrade.amount} • Date: {selectedTrade.transaction_date}
              </p>
            </div>

            <div className="space-y-3 mb-6">
              <h3 className="font-black font-primary uppercase text-slate-900 mb-4">Select Trading Platform:</h3>
              
              <button
                onClick={() => executeTrade('webull')}
                className="w-full border-2 border-slate-200 p-4 hover:border-blue-900 hover:bg-blue-50 transition-all text-left group"
                data-testid="trade-webull"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-bold text-slate-900 group-hover:text-blue-900">Webull</p>
                    <p className="text-xs text-slate-500">Commission-free trading</p>
                  </div>
                  <ExternalLink className="w-4 h-4 text-slate-400 group-hover:text-blue-900" />
                </div>
              </button>

              <button
                onClick={() => executeTrade('tdameritrade')}
                className="w-full border-2 border-slate-200 p-4 hover:border-blue-900 hover:bg-blue-50 transition-all text-left group"
                data-testid="trade-tdameritrade"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-bold text-slate-900 group-hover:text-blue-900">TD Ameritrade</p>
                    <p className="text-xs text-slate-500">Full-service brokerage</p>
                  </div>
                  <ExternalLink className="w-4 h-4 text-slate-400 group-hover:text-blue-900" />
                </div>
              </button>

              <button
                onClick={() => executeTrade('etrade')}
                className="w-full border-2 border-slate-200 p-4 hover:border-blue-900 hover:bg-blue-50 transition-all text-left group"
                data-testid="trade-etrade"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-bold text-slate-900 group-hover:text-blue-900">E*TRADE</p>
                    <p className="text-xs text-slate-500">Online investing platform</p>
                  </div>
                  <ExternalLink className="w-4 h-4 text-slate-400 group-hover:text-blue-900" />
                </div>
              </button>

              <button
                onClick={() => executeTrade('forex')}
                className="w-full border-2 border-slate-200 p-4 hover:border-blue-900 hover:bg-blue-50 transition-all text-left group"
                data-testid="trade-forex"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-bold text-slate-900 group-hover:text-blue-900">Forex.com</p>
                    <p className="text-xs text-slate-500">Forex & CFD trading</p>
                  </div>
                  <ExternalLink className="w-4 h-4 text-slate-400 group-hover:text-blue-900" />
                </div>
              </button>
            </div>

            <button
              onClick={() => setShowTradeModal(false)}
              className="btn-secondary w-full"
              data-testid="trade-cancel"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {/* Sector Trades Modal */}
      {showSectorModal && selectedSector && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setShowSectorModal(false)}>
          <div className="bg-white border-2 border-slate-200 p-8 max-w-4xl w-full mx-4 max-h-[80vh] overflow-hidden flex flex-col" onClick={(e) => e.stopPropagation()} data-testid="sector-modal">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-3xl font-black font-primary uppercase tracking-tight text-slate-900 flex items-center gap-3">
                  <span 
                    className="w-4 h-4 rounded-full" 
                    style={{ backgroundColor: sectorColors[selectedSector] || '#64748b' }}
                  ></span>
                  {selectedSector} Sector
                </h2>
                <p className="text-sm font-mono text-slate-500 mt-1">
                  {sectorTrades.length} trades by Congress
                </p>
              </div>
              <button
                onClick={() => setShowSectorModal(false)}
                className="text-slate-400 hover:text-slate-900"
                data-testid="close-sector-modal"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            {/* Sector Stats */}
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="bg-slate-50 p-4 border border-slate-200">
                <p className="text-xs font-mono uppercase text-slate-500">Total Trades</p>
                <p className="text-2xl font-bold text-slate-900">{sectorTrades.length}</p>
              </div>
              <div className="bg-green-50 p-4 border border-green-200">
                <p className="text-xs font-mono uppercase text-slate-500">Buys</p>
                <p className="text-2xl font-bold text-green-600">
                  {sectorTrades.filter(t => t.transaction_type === 'buy').length}
                </p>
              </div>
              <div className="bg-red-50 p-4 border border-red-200">
                <p className="text-xs font-mono uppercase text-slate-500">Sells</p>
                <p className="text-2xl font-bold text-red-600">
                  {sectorTrades.filter(t => t.transaction_type === 'sell').length}
                </p>
              </div>
            </div>

            {/* Trades List */}
            <div className="overflow-y-auto flex-1 border border-slate-200">
              {sectorTrades.length === 0 ? (
                <div className="p-8 text-center text-slate-500">
                  <p className="font-mono">No trades found in this sector</p>
                </div>
              ) : (
                sectorTrades.slice(0, 50).map((trade, index) => (
                  <div
                    key={index}
                    className="border-b border-slate-100 p-4 hover:bg-slate-50 transition-colors"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex items-center gap-3 flex-1">
                        <img 
                          src={`https://ui-avatars.com/api/?name=${encodeURIComponent(trade.politician_name)}&size=40&background=1E3A8A&color=fff&bold=true`}
                          alt={trade.politician_name}
                          className="w-10 h-10 rounded-full border-2 border-slate-200"
                        />
                        <div>
                          <p className="font-bold text-slate-900 text-sm">{trade.politician_name}</p>
                          <p className="text-xs text-slate-500 font-mono">{trade.politician_party}</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <a
                          href={`https://finance.yahoo.com/quote/${trade.ticker}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="font-mono font-bold text-blue-900 hover:text-blue-700 underline decoration-2 transition-colors"
                        >
                          {trade.ticker}
                        </a>
                        <div className="flex items-center justify-end gap-2 mt-1">
                          <span className={`px-2 py-0.5 text-xs font-bold font-mono uppercase ${
                            trade.transaction_type === 'buy'
                              ? 'bg-green-100 text-green-700'
                              : 'bg-red-100 text-red-700'
                          }`}>
                            {trade.transaction_type}
                          </span>
                          <span className="text-xs text-slate-500 font-mono">{trade.amount}</span>
                        </div>
                        <p className="text-xs text-slate-400 mt-1">{trade.transaction_date}</p>
                      </div>
                    </div>
                  </div>
                ))
              )}
              {sectorTrades.length > 50 && (
                <div className="p-4 text-center text-slate-500 bg-slate-50">
                  <p className="text-sm font-mono">Showing 50 of {sectorTrades.length} trades</p>
                </div>
              )}
            </div>

            <button
              onClick={() => setShowSectorModal(false)}
              className="btn-secondary w-full mt-4"
            >
              Close
            </button>
          </div>
        </div>
      )}

      {/* Live Ticker Modal */}
      {showTickerModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={() => setShowTickerModal(false)}>
          <div className="bg-slate-900 border-2 border-blue-500 p-0 max-w-6xl w-full mx-4 max-h-[90vh] overflow-hidden" onClick={(e) => e.stopPropagation()} data-testid="ticker-modal">
            {/* Ticker Header */}
            <div className="bg-slate-950 p-4 flex items-center justify-between border-b border-slate-700">
              <div className="flex items-center gap-3">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
                </span>
                <h2 className="text-2xl font-black font-primary uppercase tracking-tight text-white">Live Congressional Ticker</h2>
              </div>
              <button
                onClick={() => setShowTickerModal(false)}
                className="text-slate-400 hover:text-white transition-colors"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            {/* Main Ticker Display */}
            <div className="bg-slate-900 p-4">
              {/* Scrolling Ticker Row 1 - Trending Stocks */}
              <div className="bg-slate-800 rounded p-3 mb-4 overflow-hidden">
                <p className="text-xs text-slate-400 font-mono mb-2 uppercase tracking-wider">Most Traded by Congress</p>
                <div className="flex animate-scroll-left-slow">
                  {trendingStocks.concat(trendingStocks).map((stock, index) => (
                    <div key={index} className="flex items-center gap-3 px-4 whitespace-nowrap">
                      <a
                        href={`https://finance.yahoo.com/quote/${stock.ticker}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="font-mono font-bold text-lg text-blue-400 hover:text-blue-300"
                      >
                        {stock.ticker}
                      </a>
                      <span className="text-slate-400 text-sm">{stock.company_name?.slice(0, 20)}</span>
                      <span className={`text-sm font-bold ${index % 3 === 0 ? 'text-green-400' : index % 3 === 1 ? 'text-red-400' : 'text-green-400'}`}>
                        {index % 3 === 0 ? '▲' : index % 3 === 1 ? '▼' : '▲'} {stock.total_trades} trades
                      </span>
                      <span className="text-slate-600 mx-2">|</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Recent Trades Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 max-h-[50vh] overflow-y-auto">
                {trades.slice(0, 12).map((trade, index) => (
                  <div
                    key={index}
                    className="bg-slate-800 rounded p-3 border-l-4 border-blue-500 hover:bg-slate-750 transition-colors"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-mono font-bold text-blue-400">{trade.ticker}</span>
                      <span className={`px-2 py-0.5 text-xs font-bold uppercase rounded ${
                        trade.transaction_type === 'buy' 
                          ? 'bg-green-500/20 text-green-400' 
                          : 'bg-red-500/20 text-red-400'
                      }`}>
                        {trade.transaction_type}
                      </span>
                    </div>
                    <p className="text-white text-sm font-semibold truncate">{trade.politician_name}</p>
                    <p className="text-slate-400 text-xs">{trade.politician_party}</p>
                    <div className="flex items-center justify-between mt-2 pt-2 border-t border-slate-700">
                      <span className="text-xs text-slate-500 font-mono">{trade.amount}</span>
                      <span className="text-xs text-slate-500">{trade.transaction_date}</span>
                    </div>
                  </div>
                ))}
              </div>

              {/* Footer Stats */}
              <div className="mt-4 pt-4 border-t border-slate-700 flex items-center justify-between">
                <div className="flex items-center gap-6">
                  <div className="text-center">
                    <p className="text-2xl font-bold text-white font-mono">{statistics?.total_trades || 0}</p>
                    <p className="text-xs text-slate-400 uppercase">Total Trades</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-green-400 font-mono">{statistics?.buy_count || 0}</p>
                    <p className="text-xs text-slate-400 uppercase">Buys</p>
                  </div>
                  <div className="text-center">
                    <p className="text-2xl font-bold text-red-400 font-mono">{statistics?.sell_count || 0}</p>
                    <p className="text-xs text-slate-400 uppercase">Sells</p>
                  </div>
                </div>
                <p className="text-xs text-slate-500 font-mono">Data refreshes automatically</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;