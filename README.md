# Map Fusion Explorer

A full-stack web application for visualizing and exploring multi-source road network reconstruction experiments. This portfolio project provides an interactive interface to compare map data from different sources (GPS traces, satellite imagery, OpenStreetMap) and analyze their similarity metrics.

## Architecture

- **Frontend**: React 18 with Leaflet for interactive maps
- **Backend**: Flask REST API with SQLAlchemy ORM
- **Database**: PostgreSQL 15
- **Deployment**: Docker Compose for multi-container orchestration

In detail:

Backend (Flask)
- RESTful API with endpoints for experiments, variants, metrics, visualizations
- PostgreSQL database with SQLAlchemy ORM
- CORS enabled for frontend communication
- Gunicorn for production serving

Frontend (React)
- Three main views: ExperimentList, ExperimentDetail, MapComparison
- Leaflet integration for interactive map visualization
- React Router for navigation
- Axios for API calls
- Production-ready with nginx

Database
- Four tables: experiments, map_variants, similarity_metrics, visualizations
- Stores simplified graph data as JSON for web rendering
- Tracks multiple experiments and data sources

Data Importer
- Loads GraphML/pickle files from your map-fusion project
- Simplifies graphs for web performance (sampling nodes/edges)
- Automatically detects Berlin/Chicago datasets
- Creates all database tables

## Features

- Browse experiments and map variants
- Interactive map visualization with Leaflet
- View similarity metrics (APLS, TOPO)
- Compare different reconstruction methods
- RESTful API for data access


## Project Structure

```
map-fusion-explorer/
├── backend/                  # Flask API
│   ├── app/
│   │   ├── __init__.py       # Flask app factory
│   │   ├── config.py         # Configuration
│   │   ├── database.py       # Database setup
│   │   ├── models.py         # SQLAlchemy models
│   │   └── routes.py         # API endpoints
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                 # React app
│   ├── public/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── App.js
│   │   └── index.js
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── postgres/
│   └── init/                 # Database initialization scripts
├── docker-compose.yml
├── data_importer.py          # Import data from map-fusion project
├── .env.example
└── README.md
```

## Prerequisites

- Docker and Docker Compose
- Access to the parent `map-fusion` research project data (assumed to be at `../data`)

## Quick Start

### 1. Clone and Setup

```bash
cd map-fusion-explorer
cp .env.example .env
# Edit .env if needed
```

### 2. Start Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL on port 5432
- Flask backend on port 5000
- React frontend (via nginx) on port 3000

### 3. Import Data

```bash
# Install dependencies for data importer
pip install psycopg2-binary networkx

# Run the importer
python data_importer.py
```

The importer will:
- Create database tables
- Load graph data from `../data/graphs/`
- Import experiments for available regions (Berlin, Chicago)
- Simplify graphs for web visualization

### 4. Access the Application

Open your browser and navigate to:
- **Frontend**: http://localhost:3000
- **API**: http://localhost:5000/api/health

## API Endpoints

### Experiments
- `GET /api/experiments` - List all experiments
- `GET /api/experiments/<id>` - Get experiment details

### Map Variants
- `GET /api/experiments/<id>/variants` - List variants for an experiment
- `GET /api/variants/<id>/graph` - Get graph data for visualization

### Metrics
- `GET /api/experiments/<id>/metrics` - Get similarity metrics
- `GET /api/experiments/<id>/metrics?type=apls` - Filter by metric type

### Visualizations
- `GET /api/experiments/<id>/visualizations` - Get visualizations
- `GET /api/experiments/<id>/visualizations?type=heatmap` - Filter by type

## Database Schema

### Experiments
Stores experiment metadata and descriptions.

### Map Variants
Stores road network graphs from different sources (OSM, GPS, satellite) with simplified geometry for visualization.

### Similarity Metrics
Stores computed similarity scores (APLS, TOPO) between map variants.

### Visualizations
Stores pre-computed visualization data for charts and heatmaps.

## Development

### Backend Development

```bash
cd backend
pip install -r requirements.txt
export DATABASE_URL=postgresql://mapfusion:mapfusion@localhost:5432/mapfusion
flask run
```

### Frontend Development

```bash
cd frontend
npm install
npm start
```

The React dev server will proxy API requests to the backend at port 5000.

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it mapfusion-postgres psql -U mapfusion -d mapfusion

# View tables
\dt

# Query experiments
SELECT * FROM experiments;
```

## Data Importer Details

The `data_importer.py` script:
- Reads GraphML/pickle files from the map-fusion project
- Converts NetworkX graphs to simplified JSON format
- Samples nodes/edges to reduce data size for web rendering
- Extracts metadata (node count, edge count, bounding boxes)
- Supports multiple regions and data sources

To customize the importer:
- Modify `simplify_graph_for_json()` to adjust sampling rates
- Add new experiment types in `import_basic_experiment()`
- Extend to import similarity metrics from experiment results

## Environment Variables

See `.env.example` for configuration options:
- `DATABASE_URL` - PostgreSQL connection string
- `FLASK_ENV` - Flask environment (development/production)
- `SECRET_KEY` - Flask secret key (change in production!)
- `DATA_PATH` - Path to map-fusion data directory

## Production Deployment

For production deployment:

1. Update `.env` with secure credentials
2. Use a proper reverse proxy (nginx/traefik)
3. Enable SSL/TLS certificates
4. Use managed PostgreSQL (AWS RDS, etc.)
5. Set `SECRET_KEY` to a random string
6. Configure proper CORS settings
7. Add authentication/authorization

## Related Projects

This visualization tool is built on top of the **map-fusion** research project, which implements geometric algorithms for multi-source road network reconstruction and similarity analysis.

## License

This is a portfolio project created for demonstration purposes.

## Future Enhancements

- [ ] User authentication and saved views
- [ ] Real-time map comparison (side-by-side)
- [ ] Advanced filtering and search
- [ ] Export functionality (GeoJSON, CSV)
- [ ] Performance metrics dashboard
- [ ] Admin panel for data management
- [ ] Webhook integration for automatic imports
- [ ] Interactive metric visualization with Recharts
- [ ] Graph editing and annotation tools
