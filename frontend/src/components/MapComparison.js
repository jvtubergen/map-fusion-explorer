import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { MapContainer, TileLayer, Polyline } from 'react-leaflet';
import axios from 'axios';

function MapComparison() {
  const { id } = useParams();
  const [variants, setVariants] = useState([]);
  const [selectedVariant, setSelectedVariant] = useState(null);
  const [graphData, setGraphData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    axios.get(`/api/experiments/${id}/variants`)
      .then(response => {
        setVariants(response.data);
        if (response.data.length > 0) {
          setSelectedVariant(response.data[0].id);
        }
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [id]);

  useEffect(() => {
    if (selectedVariant) {
      axios.get(`/api/variants/${selectedVariant}/graph`)
        .then(response => {
          setGraphData(response.data);
        })
        .catch(err => {
          console.error('Error loading graph data:', err);
        });
    }
  }, [selectedVariant]);

  if (loading) return <div className="loading">Loading map data...</div>;
  if (error) return <div className="error">Error: {error}</div>;

  const defaultCenter = [52.52, 13.405]; // Berlin
  const defaultZoom = 13;

  return (
    <div className="map-comparison">
      <div className="map-controls card">
        <h3>Select Map Variant</h3>
        <select
          value={selectedVariant || ''}
          onChange={(e) => setSelectedVariant(Number(e.target.value))}
        >
          {variants.map(variant => (
            <option key={variant.id} value={variant.id}>
              {variant.name} ({variant.variant_type})
            </option>
          ))}
        </select>
        {graphData && (
          <div className="map-info">
            <p><strong>Nodes:</strong> {graphData.graph_data?.nodes?.length || 0}</p>
            <p><strong>Edges:</strong> {graphData.graph_data?.edges?.length || 0}</p>
          </div>
        )}
      </div>

      <div className="map-container card">
        <MapContainer center={defaultCenter} zoom={defaultZoom} style={{ height: '600px', width: '100%' }}>
          <TileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          />
          {graphData?.graph_data?.edges?.map((edge, idx) => (
            <Polyline
              key={idx}
              positions={edge.coordinates}
              color="#3388ff"
              weight={3}
              opacity={0.7}
            />
          ))}
        </MapContainer>
      </div>
    </div>
  );
}

export default MapComparison;
