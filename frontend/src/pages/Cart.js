import React from 'react';
import { 
  Container, Card, Table, Button, Form, Alert, 
  Row, Col  // ADD Row and Col here
} from 'react-bootstrap';
import { Link } from 'react-router-dom';
import { Trash2, ShoppingBag, ArrowLeft } from 'lucide-react';
import { useCart } from '../context/CartContext';


const Cart = () => {
  const { cart, loading, updateCartItem, removeCartItem, clearCart, itemCount, totalAmount } = useCart();

  if (loading) {
    return (
      <Container className="py-5 text-center">
        <div className="spinner-border text-primary" role="status">
          <span className="visually-hidden">Loading cart...</span>
        </div>
      </Container>
    );
  }

  if (!cart || itemCount === 0) {
    return (
      <Container className="py-5">
        <Card className="text-center py-5">
          <Card.Body>
            <ShoppingBag size={64} className="text-muted mb-3" />
            <h4>Your cart is empty</h4>
            <p className="text-muted mb-4">Add some products to your cart to see them here</p>
            <Button as={Link} to="/products" variant="primary">
              <ArrowLeft className="me-2" size={18} />
              Continue Shopping
            </Button>
          </Card.Body>
        </Card>
      </Container>
    );
  }

  return (
    <Container className="py-5">
      <h1 className="mb-4">Shopping Cart</h1>
      
      <Row>
        <Col lg={8}>
          <Card className="mb-4">
            <Card.Body>
              <Table hover responsive>
                <thead>
                  <tr>
                    <th>Product</th>
                    <th>Price</th>
                    <th>Quantity</th>
                    <th>Total</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {cart.items.map((item) => (
                    <tr key={item.id}>
                      <td>
                        <div className="d-flex align-items-center">
                          <img
                            src={item.product_image || 'https://via.placeholder.com/50'}
                            alt={item.product_name}
                            width="50"
                            height="50"
                            className="rounded me-3"
                            style={{ objectFit: 'cover' }}
                          />
                          <div>
                            <strong>{item.product_name}</strong>
                            <div className="text-muted small">{item.product_sku}</div>
                          </div>
                        </div>
                      </td>
                      <td>${item.unit_price}</td>
                      <td>
                        <Form.Select
                          value={item.quantity}
                          onChange={(e) => updateCartItem(item.id, parseInt(e.target.value))}
                          style={{ width: '80px' }}
                        >
                          {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(num => (
                            <option key={num} value={num}>{num}</option>
                          ))}
                        </Form.Select>
                      </td>
                      <td>${item.total_price}</td>
                      <td>
                        <Button
                          variant="outline-danger"
                          size="sm"
                          onClick={() => removeCartItem(item.id)}
                        >
                          <Trash2 size={16} />
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </Table>
              
              <div className="d-flex justify-content-between">
                <Button as={Link} to="/products" variant="outline-primary">
                  <ArrowLeft className="me-2" size={18} />
                  Continue Shopping
                </Button>
                <Button variant="outline-danger" onClick={clearCart}>
                  Clear Cart
                </Button>
              </div>
            </Card.Body>
          </Card>
        </Col>
        
        <Col lg={4}>
          <Card className="sticky-top" style={{ top: '20px' }}>
            <Card.Body>
              <h5 className="mb-3">Order Summary</h5>
              
              <div className="d-flex justify-content-between mb-2">
                <span>Items ({itemCount})</span>
                <span>${totalAmount.toFixed(2)}</span>
              </div>
              
              <div className="d-flex justify-content-between mb-2">
                <span>Shipping</span>
                <span>$5.00</span>
              </div>
              
              <div className="d-flex justify-content-between mb-2">
                <span>Tax</span>
                <span>${(totalAmount * 0.08).toFixed(2)}</span>
              </div>
              
              <hr />
              
              <div className="d-flex justify-content-between mb-4">
                <strong>Total</strong>
                <strong>${(totalAmount + 5 + totalAmount * 0.08).toFixed(2)}</strong>
              </div>
              
              <Button as={Link} to="/checkout" variant="primary" className="w-100">
                Proceed to Checkout
              </Button>
              
              <Alert variant="info" className="mt-3">
                <small>
                  Free shipping on orders over $50. All prices are in USD.
                </small>
              </Alert>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default Cart;
