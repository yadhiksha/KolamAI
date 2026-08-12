import React from 'react';
import { PenTool, ArrowLeft } from 'lucide-react';

/**
 * Placeholder component for the upcoming Create feature (Phase 2/3)
 * @param {object} props
 * @param {function} props.setCurrentPage - Function to set active page
 */
export default function CreatePlaceholder({ setCurrentPage }) {
  return (
    <div className="placeholder-page container">
      <div className="placeholder-card">
        <div className="feature-icon-wrapper placeholder-icon" style={{ margin: '0 auto 24px auto' }}>
          <PenTool size={32} />
        </div>
        <h2>Create a Kolam</h2>
        <p>
          In future phases, this workspace will provide an interactive grid sandbox. 
          You will be able to draw customized Kolam designs, test symmetry constraints, 
          and export vector files (SVG/PNG).
        </p>
        <button 
          className="btn btn-secondary"
          onClick={() => setCurrentPage('home')}
          style={{ width: 'auto' }}
        >
          <ArrowLeft size={16} /> Back to Dashboard
        </button>
      </div>
    </div>
  );
}
