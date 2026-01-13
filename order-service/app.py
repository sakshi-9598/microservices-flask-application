import sys
import os

# Add the parent directory to Python path to find shared module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import logging
import uuid
from datetime import datetime
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from shared.config import get_config
from shared.database import init_database, init_redis, db
from shared.utils import (
    rate_limit, cache_response, validate_request, 
    log_request, create_response
)
from models import Order, OrderItem, Cart, CartItem, Payment

# Setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

app.config['ENV'] = 'development'
#config = get_config(app.config['ENV'])
config = get_config(service_type='orders', env=app.config.get('ENV', 'development'))

app.config.from_object(config)

# Initialize
init_database(app, 'orders')
init_redis(app)
migrate = Migrate(app, db)

def verify_auth_token():
    """Verify authentication token with auth service"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    
    try:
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

def get_product_info(product_id):
    """Get product details from product service"""
    try:
        product_service_url = config.SERVICE_REGISTRY['products']
        response = requests.get(
            f"{product_service_url}/products/{product_id}",
            timeout=5
        )
        
        if response.status_code == 200:
            return response.json().get('data', {}).get('product')
    except requests.RequestException as e:
        logger.error(f"Product service error: {e}")
    
    return None

@app.before_request
def before_request():
    """Authenticate requests"""
    # Public endpoints
    public_endpoints = ['/health', '/carts/guest']
    
    # Convert endpoint to string and check
    endpoint = request.endpoint or request.path

    # Skip authentication for public endpoints
    if endpoint in public_endpoints or request.path in public_endpoints:
        return
    
    # Verify authentication
    user = verify_auth_token()
    if not user:
        return jsonify({"error": "Authentication required"}), 401
    
    request.user = user

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return create_response(data={
        "service": "order-service",
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "stats": {
            "orders": Order.query.count(),
            "pending_orders": Order.query.filter_by(status='pending').count(),
            "active_carts": Cart.query.count()
        }
    })

@app.route('/carts', methods=['GET', 'POST', 'DELETE'])
def cart_management():
    """Shopping cart management"""
    user = request.user
    
    if request.method == 'POST':
        # Add item to cart
        data = request.get_json()
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)
        
        if not product_id:
            return create_response(
                message="Product ID is required",
                status=400,
                error="PRODUCT_ID_REQUIRED"
            )
        
        # Get product info
        product = get_product_info(product_id)
        if not product:
            return create_response(
                message="Product not found",
                status=404,
                error="PRODUCT_NOT_FOUND"
            )
        
        # Check stock
        if product.get('quantity', 0) < quantity:
            return create_response(
                message="Insufficient stock",
                status=400,
                error="INSUFFICIENT_STOCK"
            )
        
        # Get or create cart
        cart = Cart.query.filter_by(user_id=user['id']).first()
        if not cart:
            cart = Cart(user_id=user['id'])
            db.session.add(cart)
            db.session.commit()
        
        # Check if product already in cart
        cart_item = CartItem.query.filter_by(
            cart_id=cart.id,
            product_id=product_id
        ).first()
        
        if cart_item:
            # Update quantity
            cart_item.quantity += quantity
            cart_item.total_price = cart_item.unit_price * cart_item.quantity
        else:
            # Add new item
            cart_item = CartItem(
                cart_id=cart.id,
                product_id=product_id,
                product_name=product['name'],
                product_sku=product.get('sku', ''),
                product_image=product.get('image_url', ''),
                unit_price=float(product['price']),
                quantity=quantity,
                total_price=float(product['price']) * quantity
            )
            db.session.add(cart_item)
        
        db.session.commit()
        
        return create_response(
            data={"cart": cart.to_dict()},
            message="Item added to cart"
        )
    
    elif request.method == 'DELETE':
        # Clear cart
        cart = Cart.query.filter_by(user_id=user['id']).first()
        if cart:
            CartItem.query.filter_by(cart_id=cart.id).delete()
            db.session.delete(cart)
            db.session.commit()
        
        return create_response(message="Cart cleared")
    
    else:  # GET
        # Get user's cart
        cart = Cart.query.filter_by(user_id=user['id']).first()
        if not cart:
            return create_response(data={"cart": None, "message": "Cart is empty"})
        
        return create_response(data={"cart": cart.to_dict()})

@app.route('/carts/items/<int:item_id>', methods=['PUT', 'DELETE'])
def cart_item_management(item_id):
    """Update or remove cart item"""
    user = request.user
    
    cart = Cart.query.filter_by(user_id=user['id']).first()
    if not cart:
        return create_response(
            message="Cart not found",
            status=404,
            error="CART_NOT_FOUND"
        )
    
    cart_item = CartItem.query.filter_by(id=item_id, cart_id=cart.id).first()
    if not cart_item:
        return create_response(
            message="Cart item not found",
            status=404,
            error="ITEM_NOT_FOUND"
        )
    
    if request.method == 'DELETE':
        db.session.delete(cart_item)
        
        # Delete cart if empty
        remaining_items = CartItem.query.filter_by(cart_id=cart.id).count()
        if remaining_items == 0:
            db.session.delete(cart)
        
        db.session.commit()
        
        return create_response(message="Item removed from cart")
    
    else:  # PUT
        data = request.get_json()
        quantity = data.get('quantity')
        
        if quantity <= 0:
            return create_response(
                message="Quantity must be greater than 0",
                status=400,
                error="INVALID_QUANTITY"
            )
        
        # Check stock
        product = get_product_info(cart_item.product_id)
        if not product or product.get('quantity', 0) < quantity:
            return create_response(
                message="Insufficient stock",
                status=400,
                error="INSUFFICIENT_STOCK"
            )
        
        cart_item.quantity = quantity
        cart_item.total_price = cart_item.unit_price * quantity
        db.session.commit()
        
        return create_response(
            data={"cart": cart.to_dict()},
            message="Cart updated"
        )

@app.route('/carts/guest', methods=['POST'])
def guest_cart():
    """Create cart for guest users"""
    data = request.get_json()
    session_id = data.get('session_id', str(uuid.uuid4()))
    
    # Check if cart exists for this session
    cart = Cart.query.filter_by(session_id=session_id).first()
    if not cart:
        cart = Cart(session_id=session_id)
        db.session.add(cart)
        db.session.commit()
    
    return create_response(data={
        "session_id": session_id,
        "cart_id": cart.id
    })

@app.route('/checkout', methods=['POST'])
@validate_request({
    'shipping_address': dict,
    'billing_address': dict,
    'payment_method': str
})
def checkout():
    """Checkout and create order"""
    user = request.user
    data = request.get_json()
    
    # Get user's cart
    cart = Cart.query.filter_by(user_id=user['id']).first()
    if not cart or len(cart.items) == 0:
        return create_response(
            message="Cart is empty",
            status=400,
            error="EMPTY_CART"
        )
    
    # Validate cart items
    for item in cart.items:
        product = get_product_info(item.product_id)
        if not product:
            return create_response(
                message=f"Product {item.product_id} no longer available",
                status=400,
                error="PRODUCT_UNAVAILABLE"
            )
        
        if product.get('quantity', 0) < item.quantity:
            return create_response(
                message=f"Insufficient stock for {product['name']}",
                status=400,
                error="INSUFFICIENT_STOCK"
            )
    
    # Generate order number
    order_number = f"ORD-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
    
    # Create order
    order = Order(
        order_number=order_number,
        user_id=user['id'],
        shipping_address=data['shipping_address'],
        billing_address=data['billing_address'],
        payment_method=data['payment_method'],
        customer_email=user['email'],
        shipping_method=data.get('shipping_method', 'standard'),
        shipping_amount=float(data.get('shipping_amount', 0)),
        tax_amount=float(data.get('tax_amount', 0)),
        discount_amount=float(data.get('discount_amount', 0))
    )
    
    db.session.add(order)
    db.session.flush()  # Get order ID
    
    # Create order items from cart items
    for cart_item in cart.items:
        product = get_product_info(cart_item.product_id)
        
        order_item = OrderItem(
            order_id=order.id,
            product_id=cart_item.product_id,
            product_name=cart_item.product_name,
            product_sku=cart_item.product_sku,
            product_image=cart_item.product_image,
            unit_price=cart_item.unit_price,
            quantity=cart_item.quantity,
            total_price=cart_item.total_price,
            product_data={
                'name': product['name'],
                'price': product['price'],
                'description': product.get('description'),
                'image_url': product.get('image_url'),
                'category': product.get('category')
            }
        )
        
        db.session.add(order_item)
    
    # Calculate totals
    order.calculate_totals()
    
    # Clear cart
    CartItem.query.filter_by(cart_id=cart.id).delete()
    db.session.delete(cart)
    
    db.session.commit()
    
    return create_response(
        data={"order": order.to_dict()},
        message="Order created successfully",
        status=201
    )

@app.route('/orders', methods=['GET'])
def list_orders():
    """List user's orders"""
    user = request.user
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')
    
    query = Order.query.filter_by(user_id=user['id'])
    
    if status:
        query = query.filter_by(status=status)
    
    orders = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return create_response(data={
        "orders": [order.to_dict() for order in orders.items],
        "pagination": {
            "page": orders.page,
            "per_page": orders.per_page,
            "total": orders.total,
            "pages": orders.pages
        }
    })

@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get specific order"""
    user = request.user
    
    order = Order.query.get_or_404(order_id)
    
    # Users can only see their own orders unless admin
    if order.user_id != user['id'] and user.get('role') != 'admin':
        return create_response(
            message="Access denied",
            status=403,
            error="FORBIDDEN"
        )
    
    return create_response(data={"order": order.to_dict()})

@app.route('/orders/<int:order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    """Cancel an order"""
    user = request.user
    
    order = Order.query.get_or_404(order_id)
    
    # Check permissions
    if order.user_id != user['id'] and user.get('role') != 'admin':
        return create_response(
            message="Access denied",
            status=403,
            error="FORBIDDEN"
        )
    
    # Check if order can be cancelled
    if order.status not in ['pending', 'processing']:
        return create_response(
            message=f"Cannot cancel order in {order.status} status",
            status=400,
            error="CANCEL_NOT_ALLOWED"
        )
    
    order.status = 'cancelled'
    order.cancelled_at = datetime.utcnow()
    order.payment_status = 'refunded' if order.payment_status == 'paid' else 'cancelled'
    
    db.session.commit()
    
    return create_response(
        data={"order": order.to_dict()},
        message="Order cancelled"
    )

@app.route('/orders/<int:order_id>/payment', methods=['POST'])
def process_payment(order_id):
    """Process payment for an order (simulated)"""
    user = request.user
    
    order = Order.query.get_or_404(order_id)
    
    # Check permissions
    if order.user_id != user['id'] and user.get('role') != 'admin':
        return create_response(
            message="Access denied",
            status=403,
            error="FORBIDDEN"
        )
    
    if order.payment_status == 'paid':
        return create_response(
            message="Order already paid",
            status=400,
            error="ALREADY_PAID"
        )
    
    # Simulate payment processing
    payment = Payment(
        order_id=order.id,
        payment_method=order.payment_method,
        amount=order.total_amount,
        status='completed',
        completed_at=datetime.utcnow()
    )
    
    order.payment_status = 'paid'
    order.paid_at = datetime.utcnow()
    order.status = 'processing'
    
    db.session.add(payment)
    db.session.commit()
    
    return create_response(
        data={
            "order": order.to_dict(),
            "payment": payment.to_dict()
        },
        message="Payment processed successfully"
    )

@app.route('/admin/orders', methods=['GET'])
def admin_list_orders():
    """Admin: List all orders"""
    user = request.user
    
    if user.get('role') != 'admin':
        return create_response(
            message="Admin access required",
            status=403,
            error="FORBIDDEN"
        )
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    # Filtering
    status = request.args.get('status')
    payment_status = request.args.get('payment_status')
    user_id = request.args.get('user_id', type=int)
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    
    query = Order.query
    
    if status:
        query = query.filter_by(status=status)
    if payment_status:
        query = query.filter_by(payment_status=payment_status)
    if user_id:
        query = query.filter_by(user_id=user_id)
    if date_from:
        query = query.filter(Order.created_at >= date_from)
    if date_to:
        query = query.filter(Order.created_at <= date_to)
    
    orders = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Calculate statistics
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    pending_orders = Order.query.filter_by(status='pending').count()
    
    return create_response(data={
        "orders": [order.to_dict() for order in orders.items],
        "statistics": {
            "total_orders": total_orders,
            "total_revenue": float(total_revenue),
            "pending_orders": pending_orders,
            "avg_order_value": float(total_revenue / total_orders if total_orders > 0 else 0)
        },
        "pagination": {
            "page": orders.page,
            "per_page": orders.per_page,
            "total": orders.total,
            "pages": orders.pages
        }
    })

@app.route('/admin/orders/<int:order_id>/status', methods=['PUT'])
def admin_update_order_status(order_id):
    """Admin: Update order status"""
    user = request.user
    
    if user.get('role') != 'admin':
        return create_response(
            message="Admin access required",
            status=403,
            error="FORBIDDEN"
        )
    
    order = Order.query.get_or_404(order_id)
    data = request.get_json()
    new_status = data.get('status')
    
    if not new_status:
        return create_response(
            message="Status is required",
            status=400,
            error="STATUS_REQUIRED"
        )
    
    valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded']
    if new_status not in valid_statuses:
        return create_response(
            message=f"Invalid status. Must be one of: {', '.join(valid_statuses)}",
            status=400,
            error="INVALID_STATUS"
        )
    
    # Update timestamps based on status
    order.status = new_status
    if new_status == 'shipped' and not order.shipped_at:
        order.shipped_at = datetime.utcnow()
    elif new_status == 'delivered' and not order.delivered_at:
        order.delivered_at = datetime.utcnow()
    
    db.session.commit()
    
    return create_response(
        data={"order": order.to_dict()},
        message="Order status updated"
    )

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(host='0.0.0.0', port=5003, debug=config.DEBUG)