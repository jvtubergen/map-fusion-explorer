from flask import Blueprint, jsonify, request
from .database import get_db
from .models import Experiment, MapVariant, SimilarityMetric, Visualization

api = Blueprint('api', __name__)

@api.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

@api.route('/experiments', methods=['GET'])
def get_experiments():
    db = get_db()
    experiments = db.query(Experiment).all()
    return jsonify([{
        'id': exp.id,
        'name': exp.name,
        'description': exp.description,
        'created_at': exp.created_at.isoformat(),
        'metadata': exp.metadata
    } for exp in experiments])

@api.route('/experiments/<int:experiment_id>', methods=['GET'])
def get_experiment(experiment_id):
    db = get_db()
    exp = db.query(Experiment).filter_by(id=experiment_id).first()
    if not exp:
        return jsonify({'error': 'Experiment not found'}), 404

    return jsonify({
        'id': exp.id,
        'name': exp.name,
        'description': exp.description,
        'created_at': exp.created_at.isoformat(),
        'metadata': exp.metadata
    })

@api.route('/experiments/<int:experiment_id>/variants', methods=['GET'])
def get_variants(experiment_id):
    db = get_db()
    variants = db.query(MapVariant).filter_by(experiment_id=experiment_id).all()
    return jsonify([{
        'id': var.id,
        'variant_type': var.variant_type,
        'name': var.name,
        'node_count': var.node_count,
        'edge_count': var.edge_count,
        'bounds': var.bounds,
        'created_at': var.created_at.isoformat()
    } for var in variants])

@api.route('/variants/<int:variant_id>/graph', methods=['GET'])
def get_variant_graph(variant_id):
    db = get_db()
    variant = db.query(MapVariant).filter_by(id=variant_id).first()
    if not variant:
        return jsonify({'error': 'Variant not found'}), 404

    return jsonify({
        'id': variant.id,
        'variant_type': variant.variant_type,
        'name': variant.name,
        'graph_data': variant.graph_data
    })

@api.route('/experiments/<int:experiment_id>/metrics', methods=['GET'])
def get_metrics(experiment_id):
    db = get_db()
    metric_type = request.args.get('type')
    query = db.query(SimilarityMetric).filter_by(experiment_id=experiment_id)

    if metric_type:
        query = query.filter_by(metric_type=metric_type)

    metrics = query.all()
    return jsonify([{
        'id': m.id,
        'source_variant_id': m.source_variant_id,
        'target_variant_id': m.target_variant_id,
        'metric_type': m.metric_type,
        'score': m.score,
        'details': m.details,
        'created_at': m.created_at.isoformat()
    } for m in metrics])

@api.route('/experiments/<int:experiment_id>/visualizations', methods=['GET'])
def get_visualizations(experiment_id):
    db = get_db()
    viz_type = request.args.get('type')
    query = db.query(Visualization).filter_by(experiment_id=experiment_id)

    if viz_type:
        query = query.filter_by(visualization_type=viz_type)

    visualizations = query.all()
    return jsonify([{
        'id': viz.id,
        'visualization_type': viz.visualization_type,
        'title': viz.title,
        'data': viz.data,
        'config': viz.config,
        'created_at': viz.created_at.isoformat()
    } for viz in visualizations])
