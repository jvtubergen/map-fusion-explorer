import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';

function ExperimentDetail() {
  const { id } = useParams();
  const [experiment, setExperiment] = useState(null);
  const [variants, setVariants] = useState([]);
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([
      axios.get(`/api/experiments/${id}`),
      axios.get(`/api/experiments/${id}/variants`),
      axios.get(`/api/experiments/${id}/metrics`)
    ])
      .then(([expRes, varRes, metRes]) => {
        setExperiment(expRes.data);
        setVariants(varRes.data);
        setMetrics(metRes.data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [id]);

  if (loading) return <div className="loading">Loading experiment...</div>;
  if (error) return <div className="error">Error: {error}</div>;
  if (!experiment) return <div className="error">Experiment not found</div>;

  return (
    <div>
      <h2>{experiment.name}</h2>
      <div className="card">
        <p>{experiment.description}</p>
        <p><strong>Created:</strong> {new Date(experiment.created_at).toLocaleString()}</p>
      </div>

      <div className="card">
        <h3>Map Variants ({variants.length})</h3>
        <div className="variants-grid">
          {variants.map(variant => (
            <div key={variant.id} className="variant-item">
              <h4>{variant.name}</h4>
              <p><strong>Type:</strong> {variant.variant_type}</p>
              <p><strong>Nodes:</strong> {variant.node_count?.toLocaleString()}</p>
              <p><strong>Edges:</strong> {variant.edge_count?.toLocaleString()}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <h3>Similarity Metrics ({metrics.length})</h3>
        {metrics.length === 0 ? (
          <p>No metrics available</p>
        ) : (
          <table className="metrics-table">
            <thead>
              <tr>
                <th>Metric Type</th>
                <th>Source</th>
                <th>Target</th>
                <th>Score</th>
              </tr>
            </thead>
            <tbody>
              {metrics.map(metric => (
                <tr key={metric.id}>
                  <td>{metric.metric_type.toUpperCase()}</td>
                  <td>{variants.find(v => v.id === metric.source_variant_id)?.name || 'Unknown'}</td>
                  <td>{variants.find(v => v.id === metric.target_variant_id)?.name || 'Unknown'}</td>
                  <td>{metric.score?.toFixed(4)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Link to={`/comparison/${id}`} className="button">
        View Map Comparison
      </Link>
    </div>
  );
}

export default ExperimentDetail;
