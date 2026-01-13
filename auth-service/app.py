import sys
import os

# Add the parent directory to Python path to find shared module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from shared.config import get_config
from shared.database import init_database, init_redis, db
from shared.utils import (
    rate_limit, cache_response, validate_request, 
    log_request, create_response, verify_token
)
from models import User, Token, Session
from sqlalchemy import text
from shared.database import get_redis  # Add this
import uuid

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Load configuration
app.config['ENV'] = 'development'
#config = get_config(app.config['ENV'])
# With this:
config = get_config(service_type='auth', env=app.config.get('ENV', 'development'))


# Apply config to app
app.config.from_object(config)

# Initialize database and Redis
init_database(app, 'auth')
init_redis(app)
migrate = Migrate(app, db)

@app.before_request
def before_request():
    """Log request and verify authentication for protected routes"""
    log_request()
    
    # Skip auth for public endpoints
    public_endpoints = ['/health', '/auth/login', '/auth/register', '/docs']
    if request.path in public_endpoints or request.path.startswith('/static'):
        return
    
    # Check for token in headers
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"error": "Authorization token required"}), 401
    
    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    
    if not payload:
        return jsonify({"error": "Invalid or expired token"}), 401
    
    # Check if token exists in database and is not revoked
    db_token = Token.query.filter_by(token=token, is_revoked=False).first()
    if not db_token or not db_token.is_valid():
        return jsonify({"error": "Token revoked or expired"}), 401
    
    # Attach user info to request for use in endpoints
    request.user_id = payload['user_id']
    request.user_role = payload['role']

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint - FINAL FIXED VERSION"""
    from sqlalchemy import text  # Add this import
    
    # Database check with text() wrapper
    try:
        db.session.execute(text('SELECT 1'))  # WRAP IN text()
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected: {str(e)}"
    
    # Redis check
    try:
        from shared.database import redis_client
        if redis_client and redis_client.ping():
            redis_status = "connected"
        else:
            redis_status = "disconnected"
    except Exception as e:
        redis_status = f"disconnected: {str(e)}"
    
    # Get stats
    user_count = User.query.count()
    session_count = Session.query.filter(Session.expires_at > datetime.utcnow()).count()
    
    return create_response(data={
        "service": "auth-service",
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "redis": redis_status,
        "stats": {
            "users": user_count,
            "active_sessions": session_count
        }
    })

@app.route('/auth/register', methods=['POST'])
@rate_limit(key_prefix='register', limit=5, period=3600)  # 5 registrations per hour
@validate_request({
    'username': str,
    'email': str,
    'password': str
})
def register():
    """Register new user"""
    data = request.get_json()
    
    # Check if user already exists
    if User.query.filter_by(username=data['username']).first():
        return create_response(
            message="Username already exists",
            status=400,
            error="USER_EXISTS"
        )
    
    if User.query.filter_by(email=data['email']).first():
        return create_response(
            message="Email already registered",
            status=400,
            error="EMAIL_EXISTS"
        )
    
    # Create new user
    user = User(
        username=data['username'],
        email=data['email'],
        role=data.get('role', 'user')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    # Generate tokens
    access_token = user.generate_token('access')
    refresh_token = user.generate_token('refresh')
    
    return create_response(data={
        "user": user.to_dict(),
        "tokens": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_in": config.JWT_ACCESS_TOKEN_EXPIRES
        }
    }, message="User registered successfully", status=201)

@app.route('/auth/login', methods=['POST'])
@rate_limit(key_prefix='login', limit=10, period=3600)  # 10 login attempts per hour
@validate_request({
    'username': str,
    'password': str
})
def login():
    """User login"""
    data = request.get_json()
    
    # Find user
    user = User.query.filter_by(username=data['username']).first()
    if not user or not user.check_password(data['password']):
        return create_response(
            message="Invalid username or password",
            status=401,
            error="INVALID_CREDENTIALS"
        )
    
    if not user.is_active:
        return create_response(
            message="Account is deactivated",
            status=403,
            error="ACCOUNT_DEACTIVATED"
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    
    # Create session
    session_id = str(uuid.uuid4())
    session = Session(
        id=session_id,
        user_id=user.id,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string if request.user_agent else None,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    
    db.session.add(session)
    db.session.commit()
    
    # Generate tokens
    access_token = user.generate_token('access')
    refresh_token = user.generate_token('refresh')
    
    return create_response(data={
        "user": user.to_dict(),
        "session_id": session_id,
        "tokens": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_in": config.JWT_ACCESS_TOKEN_EXPIRES
        }
    }, message="Login successful")

@app.route('/auth/refresh', methods=['POST'])
@validate_request({
    'refresh_token': str
})
def refresh_token():
    """Refresh access token"""
    data = request.get_json()
    
    # Verify refresh token
    payload = verify_token(data['refresh_token'])
    if not payload or payload.get('type') != 'refresh':
        return create_response(
            message="Invalid refresh token",
            status=401,
            error="INVALID_TOKEN"
        )
    
    # Check if token exists and is valid
    db_token = Token.query.filter_by(
        token=data['refresh_token'],
        token_type='refresh',
        is_revoked=False
    ).first()
    
    if not db_token or not db_token.is_valid():
        return create_response(
            message="Refresh token expired or revoked",
            status=401,
            error="TOKEN_EXPIRED"
        )
    
    # Get user
    user = User.query.get(payload['user_id'])
    if not user or not user.is_active:
        return create_response(
            message="User not found or inactive",
            status=401,
            error="USER_INACTIVE"
        )
    
    # Generate new access token
    access_token = user.generate_token('access')
    
    return create_response(data={
        "access_token": access_token,
        "expires_in": config.JWT_ACCESS_TOKEN_EXPIRES
    }, message="Token refreshed")

@app.route('/auth/logout', methods=['POST'])
def logout():
    """Logout user"""
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
        
        # Revoke token
        db_token = Token.query.filter_by(token=token).first()
        if db_token:
            db_token.revoke()
        
        # Get session ID from request or create dummy
        session_id = request.get_json().get('session_id') if request.is_json else None
        if session_id:
            session = Session.query.get(session_id)
            if session:
                db.session.delete(session)
        
        db.session.commit()
    
    return create_response(message="Logout successful")

@app.route('/auth/verify', methods=['GET'])
@cache_response(ttl=60)  # Cache for 1 minute
def verify():
    """Verify token and get user info"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return create_response(
            message="Token required",
            status=401,
            error="TOKEN_REQUIRED"
        )
    
    token = auth_header.split(' ')[1]
    payload = verify_token(token)
    
    if not payload:
        return create_response(
            message="Invalid token",
            status=401,
            error="INVALID_TOKEN"
        )
    
    # Get user
    user = User.query.get(payload['user_id'])
    if not user or not user.is_active:
        return create_response(
            message="User not found",
            status=404,
            error="USER_NOT_FOUND"
        )
    
    return create_response(data={
        "user": user.to_dict(),
        "token_info": {
            "exp": payload.get('exp'),
            "role": payload.get('role'),
            "issued_at": payload.get('iat')
        }
    })

@app.route('/auth/users', methods=['GET'])
def list_users():
    """List users (admin only)"""
    # Check if user is admin
    if not hasattr(request, 'user_role') or request.user_role != 'admin':
        return create_response(
            message="Admin access required",
            status=403,
            error="FORBIDDEN"
        )
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    users = User.query.paginate(page=page, per_page=per_page, error_out=False)
    
    return create_response(data={
        "users": [user.to_dict() for user in users.items],
        "pagination": {
            "page": users.page,
            "per_page": users.per_page,
            "total": users.total,
            "pages": users.pages
        }
    })

@app.route('/auth/users/<int:user_id>', methods=['GET'])
@cache_response(ttl=300, key_prefix='user')
def get_user(user_id):
    """Get user by ID"""
    user = User.query.get_or_404(user_id)
    
    # Users can only see their own profile unless they're admin
    if hasattr(request, 'user_id') and request.user_id != user_id and request.user_role != 'admin':
        return create_response(
            message="Access denied",
            status=403,
            error="FORBIDDEN"
        )
    
    return create_response(data={"user": user.to_dict()})

@app.route('/auth/profile', methods=['GET', 'PUT'])
def profile():
    """Get or update current user's profile"""
    if not hasattr(request, 'user_id'):
        return create_response(
            message="Authentication required",
            status=401,
            error="UNAUTHORIZED"
        )
    
    user = User.query.get(request.user_id)
    if not user:
        return create_response(
            message="User not found",
            status=404,
            error="USER_NOT_FOUND"
        )
    
    if request.method == 'PUT':
        data = request.get_json()
        
        if 'email' in data and data['email'] != user.email:
            # Check if email is already taken
            existing = User.query.filter_by(email=data['email']).first()
            if existing and existing.id != user.id:
                return create_response(
                    message="Email already in use",
                    status=400,
                    error="EMAIL_EXISTS"
                )
            user.email = data['email']
        
        if 'password' in data:
            user.set_password(data['password'])
        
        db.session.commit()
        
        return create_response(
            data={"user": user.to_dict()},
            message="Profile updated successfully"
        )
    
    return create_response(data={"user": user.to_dict()})

if __name__ == '__main__':
    # Create tables if they don't exist
    with app.app_context():
        db.create_all()
    
    app.run(host='0.0.0.0', port=5001, debug=config.DEBUG)