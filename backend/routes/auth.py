from flask import Blueprint, request, session, jsonify
import hashlib
import hmac
import json
import os

auth_bp = Blueprint('auth', __name__)

# Load user data (in production, use database)
with open('data/processed/ecd_data.json', 'r') as f:
    ECD_DATA = json.load(f)

def hash_password(password):
    """Simple password hashing for hackathon"""
    return hashlib.sha256(password.encode()).hexdigest()

def validate_awc_code(awc_code):
    """Check if AWC code exists"""
    return str(awc_code) in ECD_DATA['awc_codes']

def validate_child_id(child_id):
    """Check if child ID exists"""
    return child_id in ECD_DATA['children']

@auth_bp.route('/login', methods=['POST'])
def login():
    """Handle user login"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    # Simple validation for hackathon
    if username.startswith('state_'):
        session['user'] = {
            'role': 'state',
            'username': username,
            'permissions': ['view_all', 'export_data', 'manage_users']
        }
        return jsonify({'success': True, 'role': 'state'})

    elif username.startswith('district_'):
        district = username.replace('district_', '')
        if district in ECD_DATA['districts']:
            session['user'] = {
                'role': 'district',
                'username': username,
                'district': district,
                'permissions': ['view_district', 'export_district']
            }
            return jsonify({'success': True, 'role': 'district'})

    elif username.startswith('mandal_'):
        mandal = username.replace('mandal_', '')
        if mandal in ECD_DATA['mandals']:
            session['user'] = {
                'role': 'mandal',
                'username': username,
                'mandal': mandal,
                'permissions': ['view_mandal', 'export_mandal']
            }
            return jsonify({'success': True, 'role': 'mandal'})

    elif username.startswith('supervisor_'):
        session['user'] = {
            'role': 'supervisor',
            'username': username,
            'permissions': ['view_supervisor', 'manage_awc']
        }
        return jsonify({'success': True, 'role': 'supervisor'})

    elif username.startswith('awc_'):
        awc_code = username.replace('awc_', '')
        if validate_awc_code(awc_code):
            session['user'] = {
                'role': 'awc',
                'username': username,
                'awc_code': awc_code,
                'permissions': ['view_awc', 'update_children']
            }
            return jsonify({'success': True, 'role': 'awc'})

    elif username.startswith('parent_'):
        child_id = username.replace('parent_', '')
        if validate_child_id(child_id):
            session['user'] = {
                'role': 'parent',
                'username': username,
                'child_id': child_id,
                'permissions': ['view_child']
            }
            return jsonify({'success': True, 'role': 'parent'})

    return jsonify({'error': 'Invalid credentials'}), 401

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Handle user logout"""
    session.clear()
    return jsonify({'success': True})

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current logged in user info"""
    if 'user' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    return jsonify(session['user'])

@auth_bp.route('/register/parent', methods=['POST'])
def register_parent():
    """Register a new parent/child"""
    data = request.get_json()
    
    # Generate new child ID
    import random
    new_id = f"AP_ECD_{random.randint(1001, 9999)}"
    
    # In production, save to database
    return jsonify({
        'success': True,
        'child_id': new_id,
        'message': 'Registration successful'
    })

@auth_bp.route('/validate/awc/<awc_code>', methods=['GET'])
def validate_awc(awc_code):
    """Validate if AWC code exists"""
    return jsonify({'valid': validate_awc_code(awc_code)})

@auth_bp.route('/validate/child/<child_id>', methods=['GET'])
def validate_child(child_id):
    """Validate if child ID exists"""
    return jsonify({'valid': validate_child_id(child_id)})