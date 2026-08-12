import React from 'react';
import { Eye, ArrowLeft } from 'lucide-react';

/**
 * Placeholder component for the upcoming Analyze feature (Phase 2)
 * @param {object} props
 * @param {function} props.setCurrentPage - Function to set active page
 */
export default function AnalyzePlaceholder({ setCurrentPage }) {
  return (
    <div className="placeholder-page container">
      <div className="placeholder-card">
        <div className="feature-icon-wrapper placeholder-icon" style={{ margin: '0 auto 24px auto' }}>
          <Eye size={32} />
        </div>
        <h2>Kolam Analysis (Phase 2)</h2>
        <p>
          In Phase 2, this section will allow you to upload images of traditional Kolam designs. 
          The computer vision module will detect grid points (pullis), analyze design symmetry, 
          and identify mathematical structures.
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
