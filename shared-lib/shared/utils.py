import json
import time
import hashlib
import logging
from functools import wraps
from flask import request, jsonify, current_app
import jwt
from shared.database import get_redis

logger = logging.getLogger(__name__)

def rate_limit(key_prefix='rl', limit=100, period=3600):
    """Rate limiting decorator"""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            redis_client = get_redis()
            if not redis_client:
                return f(*args, **kwargs)
            
            # Create rate limit key
            key = f"{key_prefix}:{request.remote_addr}:{request.endpoint}"
            
            # Get current count
            current = redis_client.get(key)
            if current and int(current) >= limit:
                return jsonify({
                    "error": "Rate limit exceeded",
                    "limit": limit,
                    "period": period
                }), 429
            
            # Increment count
            pipe = redis_client.pipeline()
            pipe.incr(key, 1)
            pipe.expire(key, period)
            pipe.execute()
            
            return f(*args, **kwargs)
        return wrapped
    return decorator

def cache_response(ttl=300, key_prefix='cache'):
    """Cache API responses"""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            redis_client = get_redis()
            if not redis_client:
                return f(*args, **kwargs)
            
            # Create cache key from request
            cache_key = f"{key_prefix}:{request.path}:{hash(str(request.args))}"
            
            # Try to get from cache
            cached = redis_client.get(cache_key)
            if cached:
                return jsonify(json.loads(cached))
            
            # Execute function and cache result
            response = f(*args, **kwargs)
            
            if response and isinstance(response, tuple) and len(response) == 2:
                data, status = response
                if status == 200:
                    redis_client.setex(cache_key, ttl, json.dumps(data.get_json()))
            
            return response
        return wrapped
    return decorator

def generate_token(user_id, username, role='user'):
    """Generate JWT token"""
    from shared.config import get_config
    
    config = get_config()
    
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': time.time() + config.JWT_ACCESS_TOKEN_EXPIRES,
        'iat': time.time()
    }
    
    token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
    return token

def verify_token(token):
    """Verify JWT token"""
    from shared.config import get_config
    
    config = get_config()
    
    try:
        payload = jwt.decode(token, config.JWT_SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("Token has expired")
        return None
    except jwt.InvalidTokenError:
        logger.warning("Invalid token")
        return None

def validate_request(schema):
    """Validate request data against schema"""
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            data = request.get_json()
            if not data:
                return jsonify({"error": "No data provided"}), 400
            
            # Basic validation (for production, use marshmallow/cerberus)
            missing_fields = []
            for field, field_type in schema.items():
                if field not in data:
                    missing_fields.append(field)
                elif not isinstance(data[field], field_type):
                    return jsonify({
                        "error": f"Field '{field}' must be of type {field_type.__name__}"
                    }), 400
            
            if missing_fields:
                return jsonify({
                    "error": f"Missing required fields: {', '.join(missing_fields)}"
                }), 400
            
            return f(*args, **kwargs)
        return wrapped
    return decorator

def log_request():
    """Log request details"""
    logger.info(f"{request.method} {request.path} - {request.remote_addr}")
    if request.method in ['POST', 'PUT', 'PATCH']:
        logger.debug(f"Request data: {request.get_json()}")

def create_response(data=None, message="Success", status=200, error=None):
    """Standardized API response"""
    response = {
        "success": status < 400,
        "message": message,
        "data": data,
        "timestamp": time.time(),
        "error": error
    }
    return jsonify(response), status