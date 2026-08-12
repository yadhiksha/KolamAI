import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import KolamBackground from './components/KolamBackground';
import Home from './pages/Home';
import Analyze from './pages/Analyze';
import CreatePlaceholder from './pages/CreatePlaceholder';
import { checkBackendHealth } from './services/api';

export default function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [backendStatus, setBackendStatus] = useState('checking');
  const [backendMessage, setBackendMessage] = useState('');

  // Function to poll the backend API health status
  const verifyAPIHealth = async () => {
    setBackendStatus('checking');
    const result = await checkBackendHealth();
    if (result.status === 'ok') {
      setBackendStatus('online');
      setBackendMessage(result.message);
    } else {
      setBackendStatus('offline');
      setBackendMessage('');
    }
  };

  useEffect(() => {
    // Run verification check on initial load
    verifyAPIHealth();

    // Check again every 10 seconds to keep connection indicator current
    const interval = setInterval(verifyAPIHealth, 10000);
    return () => clearInterval(interval);
  }, []);

  // Simple router based on state
  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return (
          <Home 
            setCurrentPage={setCurrentPage} 
            backendStatus={backendStatus} 
            backendMessage={backendMessage} 
          />
        );
      case 'analyze':
        return <Analyze setCurrentPage={setCurrentPage} />;
      case 'create':
        return <CreatePlaceholder setCurrentPage={setCurrentPage} />;
      default:
        return (
          <Home 
            setCurrentPage={setCurrentPage} 
            backendStatus={backendStatus} 
            backendMessage={backendMessage} 
          />
        );
    }
  };

  return (
    <div className="app-container">
      {/* Kolam geometric background shapes */}
      <KolamBackground />

      {/* Main Navigation Header */}
      <Header 
        currentPage={currentPage} 
        setCurrentPage={setCurrentPage} 
        backendStatus={backendStatus} 
      />

      {/* Active Page Body */}
      <main className="main-content">
        {renderPage()}
      </main>

      {/* Simple Hackathon Footer */}
      <footer className="footer">
        <div className="container">
          <p>© 2026 KolamAI. Smart India Hackathon (SIH12507). All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
