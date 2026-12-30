import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": os.environ.get("FRONTEND_URL", "http://localhost")}})

# Configure from environment
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-secret')
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'default-jwt')
app.config['DATABASE_URL'] = os.environ.get('DATABASE_URL')
app.config['DEBUG'] = os.environ.get('DEBUG', 'False').lower() == 'true'
app.config['CORS_ALLOWED_ORIGINS'] = os.environ.get('CORS_ALLOWED_ORIGINS', '').split(',')

# Simple health check route
@app.route('/health')
def health():
    return jsonify({
        'status': 'ok',
        'message': 'GK Construction CRM API is running',
        'environment': os.environ.get('FLASK_ENV', 'development')
    })

# Auth routes (mock for Vercel deployment)
@app.route('/api/auth/signup', methods=['POST'])
def signup():
    data = request.json
    return jsonify({
        'success': True,
        'message': 'Account created. OTP verification email sent.',
        'requires_verification': True
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    return jsonify({
        'success': True,
        'message': 'OTP sent to email for verification',
        'requires_otp': True
    })

@app.route('/api/auth/verify-otp', methods=['POST'])
def verify_otp():
    return jsonify({
        'success': True,
        'message': 'OTP verified successfully',
        'is_verified': True,
        'access_token': 'mock_jwt_access',
        'refresh_token': 'mock_jwt_refresh'
    })

@app.route('/api/auth/refresh', methods=['POST'])
def refresh():
    return jsonify({
        'access_token': 'mock_jwt_access_new'
    })

# API routes (mock endpoints)
@app.route('/api/v1/users', methods=['GET', 'POST'])
def users():
    return jsonify({
        'success': True,
        'message': 'User API endpoint'
    })

@app.route('/api/v1/sites', methods=['GET', 'POST'])
def sites():
    return jsonify({
        'success': True,
        'message': 'Sites API endpoint'
    })

# Catch-all for other API routes
@app.route('/api/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def api_catchall(path):
    return jsonify({
        'success': True,
        'message': f'{path} API endpoint'
    })

# Root route
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def root(path):
    return jsonify({
        'status': 'running',
        'message': 'GK Construction CRM Backend'
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)