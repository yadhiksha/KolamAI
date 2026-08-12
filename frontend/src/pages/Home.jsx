import React from 'react';
import { Search, Compass, Paintbrush, Wifi, WifiOff, ArrowRight } from 'lucide-react';
import FeatureCard from '../components/FeatureCard';

/**
 * Main Home Landing Page Component
 * @param {object} props
 * @param {function} props.setCurrentPage - Function to set currently visible page
 * @param {string} props.backendStatus - Backend status ('online' | 'offline')
 * @param {string} props.backendMessage - Message returned by backend health check
 */
export default function Home({ setCurrentPage, backendStatus, backendMessage }) {
  const isOnline = backendStatus === 'online';

  return (
    <div className="container">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-tagline">SIH 2026 Project (SIH12507)</div>
        <h1 className="hero-title">
          Understand. Analyze. <span>Recreate.</span>
        </h1>
        <p className="hero-desc">
          KolamAI is an intelligent platform for analyzing traditional Kolam designs,
          discovering their geometric and symmetry principles, and digitally reconstructing them.
        </p>
        
        <div className="hero-actions">
          <button 
            className="btn btn-primary"
            onClick={() => setCurrentPage('analyze')}
          >
            Analyze a Kolam <ArrowRight size={18} />
          </button>
          <button 
            className="btn btn-secondary"
            onClick={() => setCurrentPage('create')}
          >
            Create a Kolam
          </button>
        </div>

        {/* API connection notice banner */}
        {isOnline ? (
          <div className="conn-alert connected">
            <Wifi size={20} />
            <div>
              <strong>Connected to Backend:</strong> {backendMessage || 'KolamAI backend is active. Sandbox environment ready.'}
            </div>
          </div>
        ) : (
          <div className="conn-alert disconnected">
            <WifiOff size={20} />
            <div>
              <strong>API Disconnected:</strong> Start the FastAPI server locally on port 8000 (<code>uvicorn main:app --reload</code>) to link services.
            </div>
          </div>
        )}
      </section>

      {/* Features Grid Section */}
      <section className="features-section">
        <div className="section-header">
          <h2 className="section-title">Design Principles & Capabilities</h2>
          <p className="section-desc">Discover the science, mathematics, and heritage embedded in Kolam geometry.</p>
        </div>
        
        <div className="features-grid">
          <FeatureCard
            title="Analyze"
            description="Upload a Kolam and identify its structural properties, including lines, curves, and nodes."
            icon={Search}
          />
          <FeatureCard
            title="Discover"
            description="Understand dots (pullis), symmetry planes, grid structures, and mathematical patterns behind layouts."
            icon={Compass}
          />
          <FeatureCard
            title="Recreate"
            description="Generate a clean vector digital reconstruction of the Kolam as standard SVG files."
            icon={Paintbrush}
          />
        </div>
      </section>
    </div>
  );
}
