import sys
import os

# Add the parent directory to Python path to find shared module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import logging
import time
import json
from datetime import datetime
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from shared.config import get_config
from shared.database import init_redis
from shared.utils import rate_limit, create_response

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

app.config['ENV'] = 'development'
config = get_config(app.config['ENV'])
app.config.from_object(config)

# Initialize Redis for rate limiting and caching
redis_client = init_redis(app)

# Service URLs for local microservices
# SERVICE_URLS = {
#     'auth': 'http://localhost:5001',
#     'products': 'http://localhost:5002',
#     'orders': 'http://localhost:5003'
# }

# Service URLs for docker microservices
SERVICE_URLS = {
    'auth': 'http://auth-service:5001',
    'products': 'http://product-service:5002',
    'orders': 'http://order-service:5003'
}

@app.route('/health', methods=['GET'])
def health():
    """Gateway health check"""
    service_status = {}
    
    for service_name, url in SERVICE_URLS.items():
        try:
            response = requests.get(f"{url}/health", timeout=5)
            service_status[service_name] = {
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "response_time": response.elapsed.total_seconds()
            }
        except requests.RequestException as e:
            service_status[service_name] = {
                "status": "unreachable",
                "error": str(e)
            }
    
    return jsonify({
        "success": True,
        "data": {
            "service": "api-gateway",
            "status": "healthy",
            "services": service_status,
            "timestamp": datetime.utcnow().isoformat()
        }
    })

@app.route('/', methods=['GET'])
def gateway_home():
    """API Documentation"""
    return jsonify({
        "service": "API Gateway",
        "version": "1.0.0",
        "endpoints": {
            "/auth/*": "Authentication and user management",
            "/products/*": "Product catalog management", 
            "/orders/*": "Order management",
            "/health": "Health status of all services"
        },
        "documentation": "Use the gateway to access all microservices"
    })

# Catch-all route for all other requests
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS'])
@rate_limit(key_prefix='gateway', limit=3000, period=7200)
def gateway_proxy(path):
    """Gateway proxy - handles all service routing"""
    
    # Normalize path (remove leading/trailing slashes)
    normalized_path = path.strip('/')
    
    # Determine which service to route to
    if normalized_path.startswith('auth'):
        target_service = SERVICE_URLS['auth']
    elif normalized_path.startswith('products'):
        target_service = SERVICE_URLS['products']
    elif normalized_path.startswith('orders'):
        target_service = SERVICE_URLS['orders']
    else:
        return jsonify({
            "success": False,
            "message": f"No service found for route: /{path}",
            "error": "ROUTE_NOT_FOUND"
        }), 404
    
    # Build target URL
    target_url = f"{target_service}/{normalized_path}"
    
    # Log the routing
    logger.info(f"Routing /{path} -> {target_url}")
    
    # Prepare headers
    headers = {key: value for key, value in request.headers if key.lower() != 'host'}
    headers['X-Forwarded-For'] = request.remote_addr
    headers['X-Forwarded-Proto'] = request.scheme
    
    try:
        # Forward the request
        response = requests.request(
            method=request.method,
            url=target_url,
            headers=headers,
            data=request.get_data(),
            params=request.args,
            cookies=request.cookies,
            timeout=30,
            allow_redirects=False
        )
        
        # Return the response
        return response.content, response.status_code, dict(response.headers)
        
    except requests.exceptions.Timeout:
        logger.error(f"Timeout forwarding to {target_url}")
        return jsonify({
            "success": False,
            "message": "Service timeout",
            "error": "GATEWAY_TIMEOUT"
        }), 504
        
    except requests.exceptions.ConnectionError:
        logger.error(f"Cannot connect to service: {target_url}")
        return jsonify({
            "success": False,
            "message": "Service unavailable",
            "error": "SERVICE_UNAVAILABLE"
        }), 503
        
    except Exception as e:
        logger.error(f"Gateway error for {target_url}: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Gateway error: {str(e)}",
            "error": "GATEWAY_ERROR"
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "message": "Endpoint not found",
        "error": "NOT_FOUND"
    }), 404

@app.errorhandler(429)
def rate_limit_exceeded(error):
    return jsonify({
        "success": False,
        "message": "Rate limit exceeded",
        "error": "RATE_LIMIT_EXCEEDED"
    }), 429

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({
        "success": False,
        "message": "Internal server error",
        "error": "INTERNAL_SERVER_ERROR"
    }), 500

if __name__ == '__main__':
    print("=" * 60)
    print("API Gateway Starting...")
    print(f"Service Routes:")
    print(f"  /auth/*     -> {SERVICE_URLS['auth']}")
    print(f"  /products/* -> {SERVICE_URLS['products']}")
    print(f"  /orders/*   -> {SERVICE_URLS['orders']}")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
