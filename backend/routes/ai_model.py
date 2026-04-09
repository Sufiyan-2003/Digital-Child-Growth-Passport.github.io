from flask import Blueprint, request, session, jsonify
import json
import numpy as np
from functools import wraps
from models.predictor import RiskPredictor
from models.train_model import train_and_save_model

ai_bp = Blueprint('ai', __name__)

# Initialize predictor
predictor = RiskPredictor('saved_model/ecd_model.pkl')

def login_required(f):
    """Decorator to require login"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

@ai_bp.route('/predict/<child_id>', methods=['GET'])
@login_required
def predict_child(child_id):
    """Get AI prediction for a specific child"""
    try:
        prediction = predictor.predict_child(child_id)
        if 'error' in prediction:
            return jsonify(prediction), 404
        return jsonify(prediction)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/batch-predict/<awc_code>', methods=['GET'])
@login_required
def batch_predict_awc(awc_code):
    """Get AI predictions for all children in an AWC"""
    try:
        predictions = predictor.predict_awc(awc_code)
        return jsonify(predictions)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/priority-list/<level>/<identifier>', methods=['GET'])
@login_required
def get_priority_list(level, identifier):
    """Get priority list of children needing immediate attention"""
    try:
        if level == 'awc':
            predictions = predictor.predict_awc(identifier)
        elif level == 'mandal':
            predictions = predictor.predict_mandal(identifier)
        elif level == 'district':
            predictions = predictor.predict_district(identifier)
        else:
            return jsonify({'error': 'Invalid level'}), 400
        
        # Sort by risk score
        predictions['predictions'].sort(key=lambda x: x['risk_score'], reverse=True)
        
        return jsonify({
            'level': level,
            'identifier': identifier,
            'priority_children': predictions['predictions'][:20],
            'total_high_risk': predictions['high_risk_count']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/retrain', methods=['POST'])
@login_required
def retrain_model():
    """Retrain the AI model with latest data"""
    # Only state admin can retrain
    if session['user']['role'] != 'state':
        return jsonify({'error': 'Forbidden'}), 403
    
    try:
        result = train_and_save_model()
        return jsonify({
            'success': True,
            'message': 'Model retrained successfully',
            'metrics': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/explain/<child_id>', methods=['GET'])
@login_required
def explain_prediction(child_id):
    """Get explanation for a child's prediction"""
    try:
        explanation = predictor.explain_prediction(child_id)
        return jsonify(explanation)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/trends/<level>/<identifier>', methods=['GET'])
@login_required
def get_risk_trends(level, identifier):
    """Get risk trends over time"""
    with open('data/processed/ecd_data.json', 'r') as f:
        data = json.load(f)
    
    # Filter children based on level
    children = {}
    for child_id, child in data['children'].items():
        if level == 'state':
            children[child_id] = child
        elif level == 'district' and child['registration']['district'] == identifier:
            children[child_id] = child
        elif level == 'mandal' and child['registration']['mandal'] == identifier:
            children[child_id] = child
        elif level == 'awc' and child['registration']['awc_code'] == identifier:
            children[child_id] = child
    
    # Calculate trends (simplified for hackathon)
    # In production, this would use historical data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
    trends = []
    
    for month in months:
        # Simulate trend data
        risk_count = sum(1 for c in children.values() 
                        if c.get('baseline_risk', {}).get('baseline_category') == 'High')
        trends.append({
            'month': month,
            'high_risk': risk_count,
            'improved': int(risk_count * 0.8)  # Simulated
        })
    
    return jsonify({
        'level': level,
        'identifier': identifier,
        'trends': trends,
        'prediction': {
            'next_month_risk': int(sum(t['high_risk'] for t in trends) / len(trends) * 0.9),
            'confidence': 85
        }
    })