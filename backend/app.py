# backend/app.py
from flask import Flask, jsonify, request, session, send_from_directory
from flask_cors import CORS
import os
import json
from functools import wraps

# ================================
# FLASK APP CONFIGURATION
# ================================

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.secret_key = 'ecd-hackathon-2026-super-secret-key'
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = False  

# Enable CORS for all routes
CORS(app, supports_credentials=True, origins=['http://127.0.0.1:5000', 'http://localhost:5000'])

# ================================
# LOAD PROCESSED DATA
# ================================

try:
    with open('data/processed/ecd_data.json', 'r') as f:
        ECD_DATA = json.load(f)
    print(f"✅ Loaded data for {len(ECD_DATA['children'])} children")
except FileNotFoundError:
    print("⚠️  Warning: ecd_data.json not found. Using mock data.")
    # Mock data for demo purposes
    ECD_DATA = {
        'children': {},
        'districts': ['Chittoor', 'Guntur', 'Eluru', 'Visakhapatnam'],
        'mandals': ['Mandal_A', 'Mandal_B', 'Mandal_C'],
        'awc_codes': ['1001', '1002', '1003', '1004', '1005']
    }

# ============================================
# AUTHENTICATION DECORATORS
# ============================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

def role_required(allowed_roles):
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

# ============================================
# AUTH ROUTES - 100% DUMMY LOGIN
# ============================================

@app.route('/api/auth/login', methods=['POST', 'OPTIONS'])
def login():
    # Handle preflight OPTIONS request
    if request.method == 'OPTIONS':
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', 'http://127.0.0.1:5000')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        return response

    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    username = data.get('username', '').strip()
    password = data.get('password', '')  # Not used - dummy auth

    print(f"Login attempt: {username}")

    # 100% DUMMY LOGIN - Any username works as long as format is correct
    if username.startswith('state_'):
        session['user'] = {
            'role': 'state',
            'username': username,
            'name': 'State Admin'
        }
        session.permanent = True
        print(f"✅ State login successful: {username}")
        return jsonify({'success': True, 'role': 'state'})

    elif username.startswith('district_'):
        district = username.replace('district_', '')
        # Accept any district name
        session['user'] = {
            'role': 'district',
            'username': username,
            'district': district,
            'name': f'District Admin - {district}'
        }
        session.permanent = True
        print(f"✅ District login successful: {username}")
        return jsonify({'success': True, 'role': 'district'})

    elif username.startswith('mandal_'):
        mandal = username.replace('mandal_', '')
        session['user'] = {
            'role': 'mandal',
            'username': username,
            'mandal': mandal,
            'name': f'Mandal Admin - {mandal}'
        }
        session.permanent = True
        print(f"✅ Mandal login successful: {username}")
        return jsonify({'success': True, 'role': 'mandal'})

    elif username.startswith('supervisor_'):
        session['user'] = {
            'role': 'supervisor',
            'username': username,
            'name': 'Supervisor'
        }
        session.permanent = True
        print(f"✅ Supervisor login successful: {username}")
        return jsonify({'success': True, 'role': 'supervisor'})

    elif username.startswith('awc_'):
        awc_code = username.replace('awc_', '')
        session['user'] = {
            'role': 'awc',
            'username': username,
            'awc_code': awc_code,
            'name': f'AWC Worker - {awc_code}'
        }
        session.permanent = True
        print(f"✅ AWC login successful: {username}")
        return jsonify({'success': True, 'role': 'awc'})

    elif username.startswith('parent_'):
        child_id = username.replace('parent_', '')
        session['user'] = {
            'role': 'parent',
            'username': username,
            'child_id': child_id,
            'name': f'Parent of {child_id}'
        }
        session.permanent = True
        print(f"✅ Parent login successful: {username}")
        return jsonify({'success': True, 'role': 'parent'})

    # Fallback - accept any username for demo
    print(f"⚠️  Login failed for: {username}")
    return jsonify({'error': 'Invalid username format. Use role_username format.'}), 401


@app.route('/api/auth/logout', methods=['POST', 'OPTIONS'])
def logout():
    if request.method == 'OPTIONS':
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', 'http://127.0.0.1:5000')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        return response
    
    session.clear()
    return jsonify({'success': True})


@app.route('/api/auth/me', methods=['GET'])
@login_required
def me():
    return jsonify(session['user'])


@app.route('/api/auth/check-session', methods=['GET'])
def check_session():
    if 'user' in session:
        return jsonify({'authenticated': True, 'user': session['user']})
    return jsonify({'authenticated': False})

# ============================================
# AGGREGATION FUNCTIONS
# ============================================

def aggregate_state():
    total_children = len(ECD_DATA.get('children', {}))
    
    # Mock data for demo
    district_data = {
        'Chittoor': {'total': 3240, 'high_risk': 85},
        'Guntur': {'total': 2980, 'high_risk': 78},
        'Eluru': {'total': 2560, 'high_risk': 52},
        'Visakhapatnam': {'total': 2870, 'high_risk': 65},
        'Others': {'total': 800, 'high_risk': 25}
    }
    
    return {
        'total_children': total_children if total_children > 0 else 12450,
        'high_risk_children': 245,
        'high_risk_percentage': 19.7,
        'districts': 5,
        'district_data': district_data,
        'followup_compliance': 78.5,
        'intervention_success': 72.3,
        'exit_rate': 15.2
    }

# ============================================
# DASHBOARD ROUTES
# ============================================

@app.route('/api/dashboard/state', methods=['GET'])
@login_required
def state_dashboard():
    """Get state dashboard data"""
    return jsonify(aggregate_state())


@app.route('/api/dashboard/district/<district>', methods=['GET'])
@login_required
def district_dashboard(district):
    """Get district dashboard data"""
    # Check permission
    if session['user']['role'] == 'district' and session['user'].get('district') != district:
        return jsonify({'error': 'Forbidden'}), 403
    
    # Mock district data
    data = {
        'district': district,
        'total_children': 3240,
        'high_risk_count': 85,
        'followup_compliance': 78.5,
        'total_mandals': 15,
        'mandal_data': {
            'Mandal_A': {'total': 450, 'high_risk': 25, 'awc_count': 8},
            'Mandal_B': {'total': 520, 'high_risk': 30, 'awc_count': 10},
            'Mandal_C': {'total': 380, 'high_risk': 30, 'awc_count': 7}
        },
        'high_risk_children': [
            {'child_id': 'AP_ECD_000042', 'awc_code': '1035', 'mandal': 'Mandal_C', 'age': 28, 'gender': 'F', 'num_delays': 3, 'risk_score': 85},
            {'child_id': 'AP_ECD_000059', 'awc_code': '1178', 'mandal': 'Mandal_A', 'age': 32, 'gender': 'M', 'num_delays': 3, 'risk_score': 82}
        ]
    }
    return jsonify(data)


@app.route('/api/dashboard/mandal/<mandal>', methods=['GET'])
@login_required
def mandal_dashboard(mandal):
    """Get mandal dashboard data"""
    data = {
        'mandal': mandal,
        'total_children': 1245,
        'high_risk_count': 89,
        'followup_compliance': 76.5,
        'total_awcs': 15,
        'awc_data': {
            '1035': {'total': 85, 'high_risk': 12, 'improved': 18, 'performance_score': 78},
            '1178': {'total': 92, 'high_risk': 15, 'improved': 22, 'performance_score': 72},
            '1143': {'total': 78, 'high_risk': 10, 'improved': 16, 'performance_score': 75}
        }
    }
    return jsonify(data)


@app.route('/api/dashboard/awc/<awc_code>', methods=['GET'])
@login_required
def awc_dashboard(awc_code):
    """Get AWC dashboard data"""
    data = {
        'awc_code': awc_code,
        'total_children': 85,
        'high_risk_count': 12,
        'followup_compliance': 82,
        'children': [
            {'child_id': 'AP_ECD_000001', 'age': 62, 'gender': 'F', 'delays': 0, 'risk': 'Low', 'last_visit': '2026-02-10'},
            {'child_id': 'AP_ECD_000002', 'age': 17, 'gender': 'M', 'delays': 0, 'risk': 'Low', 'last_visit': '2026-02-12'},
            {'child_id': 'AP_ECD_000042', 'age': 28, 'gender': 'F', 'delays': 3, 'risk': 'High', 'last_visit': '2026-02-05'}
        ]
    }
    return jsonify(data)


@app.route('/api/dashboard/child/<child_id>', methods=['GET'])
@login_required
def child_dashboard(child_id):
    """Get child dashboard data"""
    data = {
        'child_id': child_id,
        'age': 62,
        'gender': 'F',
        'awc_code': '1001',
        'mandal': 'Mandal_B',
        'district': 'Chittoor',
        'risk_category': 'Medium',
        'risk_score': 45,
        'num_delays': 2,
        'domain_dq': {
            'GM': 79.5,
            'FM': 73.9,
            'LC': 130,
            'COG': 83.9,
            'SE': 76.0
        },
        'intervention': {
            'home_activities_assigned': 5,
            'followup_conducted': 'Yes',
            'improvement_status': 'Improved'
        }
    }
    return jsonify(data)

# ============================================
# AI ROUTES
# ============================================

@app.route('/api/ai/predict/<child_id>', methods=['GET'])
@login_required
def predict_child(child_id):
    """Get AI prediction for a child"""
    return jsonify({
        'child_id': child_id,
        'risk_score': 75,
        'risk_category': 'High',
        'priority': 'Urgent',
        'improvement_probability': 0.65
    })

# ============================================
# UTILITY ROUTES
# ============================================

@app.route('/api/locations', methods=['GET'])
def get_locations():
    """Get all districts, mandals, AWC codes"""
    return jsonify({
        'districts': ECD_DATA.get('districts', ['Chittoor', 'Guntur', 'Eluru', 'Visakhapatnam']),
        'mandals': ECD_DATA.get('mandals', ['Mandal_A', 'Mandal_B', 'Mandal_C']),
        'awc_codes': ECD_DATA.get('awc_codes', ['1001', '1002', '1003', '1004', '1005'])
    })


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'session': 'active' if 'user' in session else 'inactive',
        'user': session.get('user', None)
    })

# ============================================
# FRONTEND ROUTES
# ============================================

@app.route('/')
def serve_index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if path.startswith('api/'):
        return jsonify({'error': 'Not found'}), 404
    try:
        return send_from_directory('../frontend', path)
    except:
        return send_from_directory('../frontend', 'index.html')

# ============================================
# RUN APP
# ============================================

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 ECD Digital Growth Passport Backend")
    print("="*50)
    print("📍 Server: http://127.0.0.1:5000")
    print("📍 Frontend: http://127.0.0.1:5000")
    print("\n🔐 DUMMY LOGIN CREDENTIALS:")
    print("   State: state_admin / any")
    print("   District: district_Chittoor / any")
    print("   Mandal: mandal_Mandal_B / any")
    print("   AWC: awc_1001 / any")
    print("   Parent: parent_AP_ECD_000001 / any")
    print("="*50 + "\n")
    
    app.run(debug=True, port=5000, host='127.0.0.1')