import React from 'react';

/**
 * Reusable Feature Card Component
 * @param {object} props
 * @param {string} props.title - Title of the feature card
 * @param {string} props.description - Feature description
 * @param {React.ComponentType} props.icon - Lucide React Icon Component
 */
export default function FeatureCard({ title, description, icon: IconComponent }) {
  return (
    <div className="feature-card">
      <div className="feature-icon-wrapper" aria-hidden="true">
        {IconComponent && <IconComponent size={28} />}
      </div>
      <h3>{title}</h3>
      <p>{description}</p>
    </div>
  );
}
