from flask import Blueprint, request, session, jsonify
import json
from functools import wraps
from utils.aggregator import (
    aggregate_state, aggregate_district, aggregate_mandal,
    aggregate_awc, get_child_details
)

dashboard_bp = Blueprint('dashboard', __name__)

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

def role_required(allowed_roles):
    """Decorator to check role permissions"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in session:
                return jsonify({'error': 'Unauthorized'}), 401
            if session['user']['role'] not in allowed_roles:
                return jsonify({'error': 'Forbidden'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@dashboard_bp.route('/state', methods=['GET'])
@login_required
@role_required(['state'])
def get_state_dashboard():
    """Get state-level dashboard data"""
    try:
        data = aggregate_state()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/district/<district>', methods=['GET'])
@login_required
@role_required(['state', 'district'])
def get_district_dashboard(district):
    """Get district-level dashboard data"""
    # Check permission
    if session['user']['role'] == 'district' and session['user'].get('district') != district:
        return jsonify({'error': 'Forbidden'}), 403
    
    try:
        data = aggregate_district(district)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/mandal/<mandal>', methods=['GET'])
@login_required
@role_required(['state', 'district', 'mandal'])
def get_mandal_dashboard(mandal):
    """Get mandal-level dashboard data"""
    # Check permission
    if session['user']['role'] == 'mandal' and session['user'].get('mandal') != mandal:
        return jsonify({'error': 'Forbidden'}), 403
    
    try:
        data = aggregate_mandal(mandal)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/awc/<awc_code>', methods=['GET'])
@login_required
@role_required(['state', 'district', 'mandal', 'supervisor', 'awc'])
def get_awc_dashboard(awc_code):
    """Get AWC-level dashboard data"""
    # Check permission
    if session['user']['role'] == 'awc' and session['user'].get('awc_code') != awc_code:
        return jsonify({'error': 'Forbidden'}), 403
    
    try:
        data = aggregate_awc(awc_code)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/child/<child_id>', methods=['GET'])
@login_required
@role_required(['state', 'district', 'mandal', 'supervisor', 'awc', 'parent'])
def get_child_dashboard(child_id):
    """Get child-level dashboard data"""
    # Check permission
    if session['user']['role'] == 'parent' and session['user'].get('child_id') != child_id:
        return jsonify({'error': 'Forbidden'}), 403
    
    try:
        data = get_child_details(child_id)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/export/<level>/<identifier>', methods=['GET'])
@login_required
def export_data(level, identifier):
    """Export dashboard data as CSV"""
    from utils.aggregator import export_to_csv
    import io
    import csv
    from flask import Response
    
    try:
        data = export_to_csv(level, identifier)
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write headers
        if data:
            writer.writerow(data[0].keys())
            for row in data:
                writer.writerow(row.values())
        
        # Return as downloadable file
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment;filename={level}_{identifier}.csv'}
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/search', methods=['GET'])
@login_required
def search_children():
    """Search for children by various criteria"""
    query = request.args.get('q', '')
    awc_code = request.args.get('awc', '')
    district = request.args.get('district', '')
    
    with open('data/processed/ecd_data.json', 'r') as f:
        data = json.load(f)
    
    results = []
    for child_id, child in data['children'].items():
        # Apply filters
        if awc_code and child['registration']['awc_code'] != awc_code:
            continue
        if district and child['registration']['district'] != district:
            continue
        if query and query.lower() not in child_id.lower():
            continue
        
        results.append({
            'child_id': child_id,
            'age': child['registration']['age_months'],
            'gender': child['registration']['gender'],
            'awc_code': child['registration']['awc_code'],
            'district': child['registration']['district'],
            'risk_category': child.get('baseline_risk', {}).get('baseline_category', 'Unknown')
        })
    
    return jsonify(results[:50])  # Limit to 50 results