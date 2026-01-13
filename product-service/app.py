import sys
import os

# Add the parent directory to Python path to find shared module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import logging
from datetime import datetime
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from shared.config import get_config
from shared.database import init_database, init_redis, db
from shared.utils import (
    rate_limit, cache_response, validate_request, 
    log_request, create_response, verify_token
)
from models import Product, Category, Brand, ProductReview

# Setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

app.config['ENV'] = 'development'
#config = get_config(app.config['ENV'])
config = get_config(service_type='products', env=app.config.get('ENV', 'development'))

app.config.from_object(config)

# Initialize
init_database(app, 'products')
init_redis(app)
migrate = Migrate(app, db)

def verify_auth_token():
    """Verify authentication token with auth service"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    
    try:
        # Call auth service to verify token
        auth_service_url = config.SERVICE_REGISTRY['auth']
        response = requests.get(
            f"{auth_service_url}/auth/verify",
            headers={'Authorization': f'Bearer {token}'},
            timeout=5
        )
        
        if response.status_code == 200:
            return response.json().get('data', {}).get('user')
    except requests.RequestException as e:
        logger.error(f"Auth service error: {e}")
    
    return None

@app.before_request
def before_request():
    """Allow public access to GET requests"""
    public_endpoints = [
        '/health',
        '/products/<int:product_id>',  # Product details
        '/products',  # Add this
        '/products/', # And this
        '/categories',
        '/brands',
        '/products/search'
    ]

    # Convert endpoint to string and check
    endpoint = request.endpoint or request.path
    
    if request.method == 'GET' or endpoint in public_endpoints or request.path in public_endpoints:
        return  # Allow all GET requests without auth
    
    # Only require auth for POST, PUT, DELETE
    # user = verify_auth_token()
    # if not user:
    #     return jsonify({"error": "Authentication required"}), 401
    
    # request.user = user
    

@app.route('/health', methods=['GET'])
def health():
    """Health check - PUBLIC endpoint"""
    try:
        # Test database
        from sqlalchemy import text
        db.session.execute(text('SELECT 1'))
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected: {str(e)}"
    
    # Test Redis
    try:
        from shared.database import redis_client
        if redis_client and redis_client.ping():
            redis_status = "connected"
        else:
            redis_status = "disconnected"
    except Exception as e:
        redis_status = f"disconnected: {str(e)}"
    
    # Get stats without requiring auth
    try:
        from models import Product, Category, Brand
        product_count = Product.query.count()
        category_count = Category.query.count()
        brand_count = Brand.query.count()
    except:
        product_count = category_count = brand_count = 0
    
    return jsonify({
        "service": "product-service",
        "status": "healthy" if db_status == "connected" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "redis": redis_status,
        "stats": {
            "products": product_count,
            "categories": category_count,
            "brands": brand_count
        }
    })

@app.route('/products', methods=['GET', 'POST'], strict_slashes=False)
@rate_limit(key_prefix='products', limit=100, period=3600)
def products():
    """List or create products"""
    if request.method == 'POST':
        # Only admin can create products
        if not hasattr(request, 'user') or request.user.get('role') != 'admin':
            return create_response(
                message="Admin access required",
                status=403,
                error="FORBIDDEN"
            )
        
        data = request.get_json()
        
        # Create product
        product = Product(
            name=data['name'],
            slug=data.get('slug', data['name'].lower().replace(' ', '-')),
            description=data.get('description'),
            price=data['price'],
            quantity=data.get('quantity', 0),
            created_by=request.user.get('id')
        )
        
        # Handle category and brand
        if data.get('category_id'):
            product.category_id = data['category_id']
        if data.get('brand_id'):
            product.brand_id = data['brand_id']
        
        db.session.add(product)
        db.session.commit()
        
        return create_response(
            data={"product": product.to_dict()},
            message="Product created",
            status=201
        )
    
    else:  # GET
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # Filtering
        category_id = request.args.get('category_id', type=int)
        brand_id = request.args.get('brand_id', type=int)
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        in_stock = request.args.get('in_stock', type=bool)
        is_active = request.args.get('is_active', True, type=bool)
        
        query = Product.query.filter_by(is_active=is_active)
        
        if category_id:
            query = query.filter_by(category_id=category_id)
        if brand_id:
            query = query.filter_by(brand_id=brand_id)
        if min_price:
            query = query.filter(Product.price >= min_price)
        if max_price:
            query = query.filter(Product.price <= max_price)
        if in_stock:
            query = query.filter(Product.quantity > 0)
        
        # Sorting
        sort_by = request.args.get('sort_by', 'created_at')
        sort_order = request.args.get('sort_order', 'desc')
        
        if sort_order == 'desc':
            query = query.order_by(getattr(Product, sort_by).desc())
        else:
            query = query.order_by(getattr(Product, sort_by).asc())
        
        # Execute query
        products = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return create_response(data={
            "products": [p.to_dict() for p in products.items],
            "pagination": {
                "page": products.page,
                "per_page": products.per_page,
                "total": products.total,
                "pages": products.pages
            }
        })

@app.route('/products/<int:product_id>', methods=['GET', 'PUT', 'DELETE'])
@cache_response(ttl=300, key_prefix='product_detail')
def product_detail(product_id):
    """Get, update, or delete specific product"""
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'DELETE':
        if not hasattr(request, 'user') or request.user.get('role') != 'admin':
            return create_response(
                message="Admin access required",
                status=403,
                error="FORBIDDEN"
            )
        
        db.session.delete(product)
        db.session.commit()
        
        return create_response(message="Product deleted")
    
    elif request.method == 'PUT':
        if not hasattr(request, 'user') or request.user.get('role') != 'admin':
            return create_response(
                message="Admin access required",
                status=403,
                error="FORBIDDEN"
            )
        
        data = request.get_json()
        
        # Update fields
        updatable_fields = ['name', 'description', 'price', 'quantity', 
                           'category_id', 'brand_id', 'is_active']
        
        for field in updatable_fields:
            if field in data:
                setattr(product, field, data[field])
        
        product.updated_by = request.user.get('id') if hasattr(request, 'user') else None
        db.session.commit()
        
        return create_response(
            data={"product": product.to_dict()},
            message="Product updated"
        )
    
    return create_response(data={"product": product.to_dict()})

@app.route('/products/search', methods=['GET'])
@cache_response(ttl=60, key_prefix='product_search')
def search_products():
    """Search products by name or description"""
    query = request.args.get('q', '')
    if not query or len(query) < 2:
        return create_response(
            message="Search query too short",
            status=400,
            error="INVALID_QUERY"
        )
    
    # Search in name and description
    products = Product.query.filter(
        (Product.name.ilike(f'%{query}%')) | 
        (Product.description.ilike(f'%{query}%'))
    ).filter_by(is_active=True).limit(50).all()
    
    return create_response(data={
        "query": query,
        "results": [p.to_dict() for p in products],
        "count": len(products)
    })

@app.route('/categories', methods=['GET', 'POST'])
def categories():
    """Category management"""
    if request.method == 'POST':
        if not hasattr(request, 'user') or request.user.get('role') != 'admin':
            return create_response(
                message="Admin access required",
                status=403,
                error="FORBIDDEN"
            )
        
        data = request.get_json()
        
        category = Category(
            name=data['name'],
            slug=data.get('slug', data['name'].lower().replace(' ', '-')),
            parent_id=data.get('parent_id')
        )
        
        db.session.add(category)
        db.session.commit()
        
        return create_response(
            data={"category": category.to_dict()},
            message="Category created",
            status=201
        )
    
    # GET - return all categories with hierarchy
    categories = Category.query.all()
    
    # Build hierarchy
    def build_tree(categories, parent_id=None):
        tree = []
        for category in categories:
            if category.parent_id == parent_id:
                node = category.to_dict()
                node['children'] = build_tree(categories, category.id)
                tree.append(node)
        return tree
    
    return create_response(data={
        "categories": build_tree(categories)
    })

@app.route('/products/<int:product_id>/reviews', methods=['GET', 'POST'])
def product_reviews(product_id):
    """Product reviews"""
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        if not hasattr(request, 'user'):
            return create_response(
                message="Authentication required",
                status=401,
                error="UNAUTHORIZED"
            )
        
        data = request.get_json()
        
        # Check if user already reviewed this product
        existing = ProductReview.query.filter_by(
            product_id=product_id,
            user_id=request.user.get('id')
        ).first()
        
        if existing:
            return create_response(
                message="You have already reviewed this product",
                status=400,
                error="DUPLICATE_REVIEW"
            )
        
        review = ProductReview(
            product_id=product_id,
            user_id=request.user.get('id'),
            rating=data['rating'],
            title=data.get('title'),
            content=data.get('content')
        )
        
        db.session.add(review)
        db.session.commit()
        
        return create_response(
            data={"review": review.to_dict()},
            message="Review submitted",
            status=201
        )
    
    # GET - list reviews
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    reviews = ProductReview.query.filter_by(
        product_id=product_id,
        is_approved=True
    ).order_by(ProductReview.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Calculate average rating
    avg_rating = db.session.query(
        db.func.avg(ProductReview.rating)
    ).filter_by(product_id=product_id, is_approved=True).scalar() or 0
    
    return create_response(data={
        "reviews": [r.to_dict() for r in reviews.items],
        "average_rating": round(float(avg_rating), 1),
        "total_reviews": reviews.total,
        "pagination": {
            "page": reviews.page,
            "per_page": reviews.per_page,
            "pages": reviews.pages
        }
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(host='0.0.0.0', port=5002, debug=config.DEBUG)