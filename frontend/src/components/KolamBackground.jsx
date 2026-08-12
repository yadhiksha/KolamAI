import React from 'react';

export default function KolamBackground() {
  return (
    <div className="kolam-bg-container" aria-hidden="true">
      {/* Left Bottom Corner Kolam */}
      <svg
        className="kolam-pattern-svg kolam-pattern-left"
        viewBox="0 0 200 200"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        {/* Draw a symmetric 4-loop pulli-kolam using math curves */}
        {/* Center Grid Dots */}
        <circle cx="100" cy="100" r="4" fill="#E07A5F" opacity="0.6" />
        <circle cx="60" cy="100" r="3" fill="#E07A5F" opacity="0.4" />
        <circle cx="140" cy="100" r="3" fill="#E07A5F" opacity="0.4" />
        <circle cx="100" cy="60" r="3" fill="#E07A5F" opacity="0.4" />
        <circle cx="100" cy="140" r="3" fill="#E07A5F" opacity="0.4" />
        
        {/* Symmetry Grid Dots (Diagonal) */}
        <circle cx="70" cy="70" r="3" fill="#E07A5F" opacity="0.4" />
        <circle cx="130" cy="70" r="3" fill="#E07A5F" opacity="0.4" />
        <circle cx="70" cy="130" r="3" fill="#E07A5F" opacity="0.4" />
        <circle cx="130" cy="130" r="3" fill="#E07A5F" opacity="0.4" />

        {/* Kolam Kambi (Lines/Loops) */}
        {/* Center Outer Rings */}
        <circle cx="100" cy="100" r="25" stroke="#E07A5F" strokeWidth="2.5" strokeDasharray="3 3" />
        
        {/* Symmetric Loop Paths */}
        <path
          d="M 100,30 C 130,30 170,70 170,100 C 170,130 130,170 100,170 C 70,170 30,130 30,100 C 30,70 70,30 100,30 Z"
          stroke="#2F3E46"
          strokeWidth="2.5"
          opacity="0.8"
        />
        <path
          d="M 60,60 C 100,30 100,30 140,60 C 170,100 170,100 140,140 C 100,170 100,170 60,140 C 30,100 30,100 60,60 Z"
          stroke="#E07A5F"
          strokeWidth="2"
          opacity="0.6"
        />
        
        {/* Outer Square Grid */}
        <rect x="50" y="50" width="100" height="100" rx="10" stroke="#2F3E46" strokeWidth="1.5" strokeDasharray="6 6" opacity="0.5" />
      </svg>

      {/* Right Top Corner Kolam */}
      <svg
        className="kolam-pattern-svg kolam-pattern-right"
        viewBox="0 0 200 200"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        <circle cx="100" cy="100" r="5" fill="#E07A5F" opacity="0.7" />
        
        {/* 8-Point Star Mandala representation of Kolam */}
        <polygon
          points="100,20 125,75 180,100 125,125 100,180 75,125 20,100 75,75"
          stroke="#E07A5F"
          strokeWidth="2.5"
          strokeLinejoin="round"
          opacity="0.7"
        />
        <polygon
          points="100,45 115,85 155,100 115,115 100,155 85,115 45,100 85,85"
          stroke="#2F3E46"
          strokeWidth="2.0"
          strokeLinejoin="round"
          opacity="0.5"
        />

        {/* Outer concentric shapes */}
        <circle cx="100" cy="100" r="55" stroke="#E07A5F" strokeWidth="1.5" strokeDasharray="5 5" opacity="0.4" />
        <circle cx="100" cy="100" r="75" stroke="#2F3E46" strokeWidth="1" opacity="0.3" />
      </svg>
    </div>
  );
}
