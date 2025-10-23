import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';

function ExperimentList() {
  const [experiments, setExperiments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    axios.get('/api/experiments')
      .then(response => {
        setExperiments(response.data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <div className="loading">Loading experiments...</div>;
  if (error) return <div className="error">Error: {error}</div>;

  return (
    <div>
      <h2>Experiments</h2>
      {experiments.length === 0 ? (
        <div className="card">
          <p>No experiments found. Run the data importer to load experiment data.</p>
        </div>
      ) : (
        <div className="experiments-grid">
          {experiments.map(exp => (
            <Link key={exp.id} to={`/experiment/${exp.id}`} className="experiment-card card">
              <h3>{exp.name}</h3>
              <p>{exp.description}</p>
              <p className="date">Created: {new Date(exp.created_at).toLocaleDateString()}</p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

export default ExperimentList;
