import React from 'react';
import { Activity, ShieldAlert, Cpu } from 'lucide-react';

/**
 * Navigation Header Component with API status indicator
 * @param {object} props
 * @param {string} props.currentPage - Name of current active page
 * @param {function} props.setCurrentPage - Setter function to switch active page
 * @param {string} props.backendStatus - Status of FastAPI backend ('online' | 'offline' | 'checking')
 */
export default function Header({ currentPage, setCurrentPage, backendStatus }) {
  const isOnline = backendStatus === 'online';
  const isChecking = backendStatus === 'checking';

  return (
    <header className="header">
      <div className="container header-inner">
        <a 
          href="#home" 
          className="logo-link"
          onClick={(e) => {
            e.preventDefault();
            setCurrentPage('home');
          }}
        >
          <span className="logo-text">
            <Cpu size={24} className="logo-dot" style={{ marginRight: '8px' }} />
            Kolam<span className="logo-dot">AI</span>
          </span>
        </a>

        <nav className="nav">
          <a
            href="#home"
            className={`nav-link ${currentPage === 'home' ? 'active' : ''}`}
            onClick={(e) => {
              e.preventDefault();
              setCurrentPage('home');
            }}
          >
            Home
          </a>
          <a
            href="#analyze"
            className={`nav-link ${currentPage === 'analyze' ? 'active' : ''}`}
            onClick={(e) => {
              e.preventDefault();
              setCurrentPage('analyze');
            }}
          >
            Analyze
          </a>
          <a
            href="#create"
            className={`nav-link ${currentPage === 'create' ? 'active' : ''}`}
            onClick={(e) => {
              e.preventDefault();
              setCurrentPage('create');
            }}
          >
            Create
          </a>

          {/* Backend Health Badge */}
          <div 
            className={`status-badge ${isOnline ? 'online' : 'offline'}`}
            title={isOnline ? 'FastAPI Backend Online' : 'FastAPI Backend Offline'}
          >
            {isOnline ? (
              <>
                <div className="status-indicator-dot" />
                <span>API Online</span>
              </>
            ) : isChecking ? (
              <>
                <Activity size={14} className="animate-spin" />
                <span>Checking API...</span>
              </>
            ) : (
              <>
                <ShieldAlert size={14} />
                <span>API Offline</span>
              </>
            )}
          </div>
        </nav>
      </div>
    </header>
  );
}
