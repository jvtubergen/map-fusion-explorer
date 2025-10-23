from sqlalchemy import Column, Integer, String, Float, JSON, DateTime, Text
from .database import Base
from datetime import datetime

class Experiment(Base):
    __tablename__ = 'experiments'

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSON)

class MapVariant(Base):
    __tablename__ = 'map_variants'

    id = Column(Integer, primary_key=True)
    experiment_id = Column(Integer, nullable=False)
    variant_type = Column(String(50), nullable=False)  # 'osm', 'gps', 'sat', 'fusion_a', etc.
    name = Column(String(255), nullable=False)
    node_count = Column(Integer)
    edge_count = Column(Integer)
    graph_data = Column(JSON)  # Stores simplified graph structure
    bounds = Column(JSON)  # Bounding box
    created_at = Column(DateTime, default=datetime.utcnow)

class SimilarityMetric(Base):
    __tablename__ = 'similarity_metrics'

    id = Column(Integer, primary_key=True)
    experiment_id = Column(Integer, nullable=False)
    source_variant_id = Column(Integer, nullable=False)
    target_variant_id = Column(Integer, nullable=False)
    metric_type = Column(String(50), nullable=False)  # 'apls', 'topo'
    score = Column(Float)
    details = Column(JSON)  # Additional metric-specific data
    created_at = Column(DateTime, default=datetime.utcnow)

class Visualization(Base):
    __tablename__ = 'visualizations'

    id = Column(Integer, primary_key=True)
    experiment_id = Column(Integer, nullable=False)
    visualization_type = Column(String(50), nullable=False)  # 'heatmap', 'comparison', 'metric_plot'
    title = Column(String(255))
    data = Column(JSON)  # Visualization data (coordinates, values, etc.)
    config = Column(JSON)  # Rendering configuration
    created_at = Column(DateTime, default=datetime.utcnow)
