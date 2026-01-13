import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Container, Row, Col, Card, Button, Badge, 
  Spinner, Alert, Form  // ADD Form here
} from 'react-bootstrap';
import { ShoppingCart, Star, Truck, Shield } from 'lucide-react';
import { productService } from '../services/api';
import { useCart } from '../context/CartContext';
import { toast } from 'react-toastify';



const ProductDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [quantity, setQuantity] = useState(1);
  const { addToCart } = useCart();

  useEffect(() => {
    loadProduct();
  }, [id]);

  const loadProduct = async () => {
    try {
      const response = await productService.getProduct(id);
      setProduct(response.data.data.product);
    } catch (error) {
      setError('Product not found');
      toast.error('Failed to load product');
    } finally {
      setLoading(false);
    }
  };

  const handleAddToCart = async () => {
    try {
      await addToCart(product.id, quantity);
      toast.success(`${product.name} added to cart`);
    } catch (error) {
      toast.error('Failed to add to cart');
    }
  };

  if (loading) {
    return (
      <Container className="py-5 text-center">
        <Spinner animation="border" variant="primary" />
        <p className="mt-3">Loading product...</p>
      </Container>
    );
  }

  if (error || !product) {
    return (
      <Container className="py-5">
        <Alert variant="danger">
          <h4>Product Not Found</h4>
          <p>The product you're looking for doesn't exist or has been removed.</p>
          <Button variant="primary" onClick={() => navigate('/products')}>
            Browse Products
          </Button>
        </Alert>
      </Container>
    );
  }

  return (
    <Container className="py-5">
      <Button variant="outline-primary" onClick={() => navigate('/products')} className="mb-4">
        ← Back to Products
      </Button>

      <Row>
        <Col lg={6} className="mb-4">
          <Card className="border-0">
            <Card.Img
              variant="top"
              src={product.image_url || 'https://via.placeholder.com/600x400'}
              className="rounded"
              style={{ objectFit: 'cover', height: '400px' }}
            />
          </Card>
        </Col>

        <Col lg={6}>
          <div className="mb-3">
            {product.category && (
              <Badge bg="info" className="me-2">{product.category}</Badge>
            )}
            {product.is_featured && (
              <Badge bg="warning">Featured</Badge>
            )}
          </div>

          <h1 className="mb-3">{product.name}</h1>
          
          <div className="d-flex align-items-center mb-3">
            <div className="text-warning me-2">
              {[...Array(5)].map((_, i) => (
                <Star key={i} size={20} fill={i < 4 ? '#ffc107' : '#e4e5e9'} />
              ))}
            </div>
            <span className="text-muted ms-2">(4.5/5.0)</span>
          </div>

          <div className="mb-4">
            <h2 className="text-primary mb-3">${product.price}</h2>
            
            <div className="d-flex align-items-center gap-4 mb-4">
              <div>
                <Truck size={20} className="text-success me-2" />
                <small>Free shipping</small>
              </div>
              <div>
                <Shield size={20} className="text-success me-2" />
                <small>30-day returns</small>
              </div>
            </div>

            <div className="mb-4">
              <h5>Quantity</h5>
              <div className="d-flex align-items-center gap-3">
                <Form.Select 
                  value={quantity}
                  onChange={(e) => setQuantity(parseInt(e.target.value))}
                  style={{ width: '100px' }}
                >
                  {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(num => (
                    <option key={num} value={num}>{num}</option>
                  ))}
                </Form.Select>
                <span className="text-muted">
                  {product.quantity > 0 ? (
                    <Badge bg="success">In Stock ({product.quantity} available)</Badge>
                  ) : (
                    <Badge bg="danger">Out of Stock</Badge>
                  )}
                </span>
              </div>
            </div>

            <div className="d-grid gap-2">
              <Button 
                variant="primary" 
                size="lg"
                onClick={handleAddToCart}
                disabled={product.quantity === 0}
              >
                <ShoppingCart className="me-2" size={20} />
                Add to Cart
              </Button>
              <Button variant="outline-primary" size="lg">
                Buy Now
              </Button>
            </div>
          </div>

          <Card className="mt-4">
            <Card.Body>
              <h5>Product Description</h5>
              <p className="mb-0">{product.description || 'No description available.'}</p>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Product Details Tabs */}
      <Row className="mt-5">
        <Col>
          <Card>
            <Card.Body>
              <h5 className="mb-3">Product Details</h5>
              <Row>
                <Col md={6}>
                  <table className="table">
                    <tbody>
                      <tr>
                        <th>SKU</th>
                        <td>{product.sku || 'N/A'}</td>
                      </tr>
                      <tr>
                        <th>Category</th>
                        <td>{product.category || 'Uncategorized'}</td>
                      </tr>
                      <tr>
                        <th>Brand</th>
                        <td>{product.brand || 'N/A'}</td>
                      </tr>
                    </tbody>
                  </table>
                </Col>
                <Col md={6}>
                  <table className="table">
                    <tbody>
                      <tr>
                        <th>Stock Status</th>
                        <td>
                          {product.quantity > 0 ? (
                            <Badge bg="success">In Stock</Badge>
                          ) : (
                            <Badge bg="danger">Out of Stock</Badge>
                          )}
                        </td>
                      </tr>
                      <tr>
                        <th>Added On</th>
                        <td>{new Date(product.created_at).toLocaleDateString()}</td>
                      </tr>
                    </tbody>
                  </table>
                </Col>
              </Row>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default ProductDetail;
