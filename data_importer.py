#!/usr/bin/env python3
"""
Data importer script for Map Fusion Explorer
Imports experiment results from the map-fusion research project into PostgreSQL
"""

import os
import sys
import json
import pickle
from pathlib import Path
from datetime import datetime
import networkx as nx
import psycopg2
from psycopg2.extras import Json

# Database connection parameters
DB_CONFIG = {
    'dbname': os.getenv('POSTGRES_DB', 'mapfusion'),
    'user': os.getenv('POSTGRES_USER', 'mapfusion'),
    'password': os.getenv('POSTGRES_PASSWORD', 'mapfusion'),
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': os.getenv('POSTGRES_PORT', '5432')
}

# Path to map-fusion data directory
DATA_DIR = Path(os.getenv('DATA_PATH', '../data'))


def create_tables(conn):
    """Create database tables if they don't exist"""
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS experiments (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata JSONB
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS map_variants (
                id SERIAL PRIMARY KEY,
                experiment_id INTEGER NOT NULL,
                variant_type VARCHAR(50) NOT NULL,
                name VARCHAR(255) NOT NULL,
                node_count INTEGER,
                edge_count INTEGER,
                graph_data JSONB,
                bounds JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS similarity_metrics (
                id SERIAL PRIMARY KEY,
                experiment_id INTEGER NOT NULL,
                source_variant_id INTEGER NOT NULL,
                target_variant_id INTEGER NOT NULL,
                metric_type VARCHAR(50) NOT NULL,
                score FLOAT,
                details JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS visualizations (
                id SERIAL PRIMARY KEY,
                experiment_id INTEGER NOT NULL,
                visualization_type VARCHAR(50) NOT NULL,
                title VARCHAR(255),
                data JSONB,
                config JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        conn.commit()


def simplify_graph_for_json(G, sample_rate=0.1):
    """Convert NetworkX graph to simplified JSON format for visualization"""
    nodes = []
    edges = []

    # Sample nodes (to reduce data size)
    sampled_nodes = list(G.nodes())[::max(1, int(1/sample_rate))]

    for node in sampled_nodes:
        if 'y' in G.nodes[node] and 'x' in G.nodes[node]:
            nodes.append({
                'id': str(node),
                'lat': G.nodes[node]['y'],
                'lon': G.nodes[node]['x']
            })

    # Get edges between sampled nodes
    sampled_node_set = set(sampled_nodes)
    for u, v, data in G.edges(data=True):
        if u in sampled_node_set and v in sampled_node_set:
            edge_data = {'source': str(u), 'target': str(v)}

            # Add geometry if available
            if 'geometry' in data:
                try:
                    coords = [(p[1], p[0]) for p in data['geometry'].coords]
                    edge_data['coordinates'] = coords
                except:
                    pass

            edges.append(edge_data)

    return {'nodes': nodes[:1000], 'edges': edges[:1000]}  # Limit size


def get_graph_bounds(G):
    """Get bounding box of graph"""
    lats = [data.get('y') for _, data in G.nodes(data=True) if 'y' in data]
    lons = [data.get('x') for _, data in G.nodes(data=True) if 'x' in data]

    if lats and lons:
        return {
            'min_lat': min(lats),
            'max_lat': max(lats),
            'min_lon': min(lons),
            'max_lon': max(lons)
        }
    return None


def import_experiment(conn, experiment_name, description, metadata=None):
    """Import or update an experiment"""
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO experiments (name, description, metadata)
            VALUES (%s, %s, %s)
            ON CONFLICT (name) DO UPDATE
            SET description = EXCLUDED.description,
                metadata = EXCLUDED.metadata
            RETURNING id;
        """, (experiment_name, description, Json(metadata or {})))

        experiment_id = cur.fetchone()[0]
        conn.commit()
        return experiment_id


def import_graph_variant(conn, experiment_id, variant_type, name, graph_path):
    """Import a graph variant from file"""
    print(f"  Loading {name}...")

    try:
        # Try loading as GraphML
        if graph_path.suffix == '.graphml':
            G = nx.read_graphml(graph_path)
        # Try loading as pickle
        elif graph_path.suffix == '.graph':
            with open(graph_path, 'rb') as f:
                G = pickle.load(f)
        else:
            print(f"    Skipping unsupported format: {graph_path.suffix}")
            return None

        node_count = G.number_of_nodes()
        edge_count = G.number_of_edges()
        graph_data = simplify_graph_for_json(G)
        bounds = get_graph_bounds(G)

        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO map_variants (experiment_id, variant_type, name, node_count, edge_count, graph_data, bounds)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id;
            """, (experiment_id, variant_type, name, node_count, edge_count, Json(graph_data), Json(bounds)))

            variant_id = cur.fetchone()[0]
            conn.commit()
            print(f"    Imported: {node_count} nodes, {edge_count} edges")
            return variant_id

    except Exception as e:
        print(f"    Error loading graph: {e}")
        return None


def import_basic_experiment(conn, region='berlin'):
    """Import a basic experiment with OSM, GPS, and SAT variants"""
    experiment_name = f"{region.title()} Multi-Source Comparison"
    description = f"Comparison of road network reconstructions from different sources for {region.title()}"

    experiment_id = import_experiment(conn, experiment_name, description, {
        'region': region,
        'sources': ['osm', 'gps', 'sat']
    })

    print(f"\nImporting experiment: {experiment_name}")

    graphs_dir = DATA_DIR / 'graphs'

    # Import OSM (ground truth)
    osm_path = graphs_dir / f'{region}_osm.graphml'
    if osm_path.exists():
        import_graph_variant(conn, experiment_id, 'osm', 'OpenStreetMap (Ground Truth)', osm_path)

    # Import GPS traces
    gps_path = graphs_dir / f'{region}_gps.graphml'
    if gps_path.exists():
        import_graph_variant(conn, experiment_id, 'gps', 'GPS Traces (Roadster)', gps_path)

    # Import Satellite inference
    sat_path = graphs_dir / f'{region}_sat.graphml'
    if sat_path.exists():
        import_graph_variant(conn, experiment_id, 'sat', 'Satellite Imagery (Sat2Graph)', sat_path)

    print(f"Experiment {experiment_id} imported successfully!\n")
    return experiment_id


def main():
    """Main import function"""
    print("Map Fusion Data Importer")
    print("=" * 50)

    if not DATA_DIR.exists():
        print(f"Error: Data directory not found: {DATA_DIR}")
        print("Make sure the map-fusion project data is accessible.")
        sys.exit(1)

    try:
        # Connect to database
        print(f"Connecting to database at {DB_CONFIG['host']}:{DB_CONFIG['port']}...")
        conn = psycopg2.connect(**DB_CONFIG)
        print("Connected successfully!\n")

        # Create tables
        print("Creating database tables...")
        create_tables(conn)
        print("Tables created successfully!\n")

        # Import experiments
        for region in ['berlin', 'chicago']:
            graphs_dir = DATA_DIR / 'graphs'
            if any(graphs_dir.glob(f'{region}_*.graphml')):
                import_basic_experiment(conn, region)

        conn.close()
        print("\nImport completed successfully!")
        print("You can now access the application at http://localhost:3000")

    except psycopg2.Error as e:
        print(f"Database error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
