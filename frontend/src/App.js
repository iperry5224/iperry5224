import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Toaster } from 'sonner';
import './App.css';
import LandingPage from './pages/LandingPage';
import Dashboard from './pages/Dashboard';
import PoliticianDetail from './pages/PoliticianDetail';
import StockDetail from './pages/StockDetail';
import AdminDashboard from './pages/AdminDashboard';
import Navigation from './components/Navigation';

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/dashboard" element={<><Navigation /><Dashboard /></>} />
          <Route path="/politician/:name" element={<><Navigation /><PoliticianDetail /></>} />
          <Route path="/stock/:ticker" element={<><Navigation /><StockDetail /></>} />
          <Route path="/admin" element={<AdminDashboard />} />
        </Routes>
      </BrowserRouter>
      <Toaster position="top-right" richColors />
    </div>
  );
}

export default App;