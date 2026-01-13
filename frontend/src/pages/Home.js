import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Container, Row, Col, Card, Button, Carousel } from 'react-bootstrap';
import { ArrowRight, ShoppingBag, Truck, Shield, CreditCard } from 'lucide-react';
import { productService } from '../services/api';
import SystemHealth from '../components/dashboard/SystemHealth';

const Home = () => {
  const [featuredProducts, setFeaturedProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFeaturedProducts();
  }, []);

  const loadFeaturedProducts = async () => {
    try {
      const response = await productService.getProducts({ is_featured: true, per_page: 4 });
      setFeaturedProducts(response.data.data.products || []);
    } catch (error) {
      console.error('Failed to load featured products:', error);
    } finally {
      setLoading(false);
    }
  };

  const features = [
    {
      icon: <ShoppingBag size={32} />,
      title: 'Wide Selection',
      description: 'Thousands of products across multiple categories'
    },
    {
      icon: <Truck size={32} />,
      title: 'Fast Delivery',
      description: 'Free shipping on orders over $50'
    },
    {
      icon: <Shield size={32} />,
      title: 'Secure Payment',
      description: '100% secure payment processing'
    },
    {
      icon: <CreditCard size={32} />,
      title: 'Easy Returns',
      description: '30-day return policy'
    }
  ];

  return (
    <div className="home-page">
      {/* Hero Section */}
      <section className="hero-section bg-primary text-white py-5 mb-5">
        <Container>
          <Row className="align-items-center">
            <Col lg={6}>
              <h1 className="display-4 fw-bold mb-4">Three-Tier Microservices E-Commerce</h1>
              <p className="lead mb-4">
                A complete microservices architecture with React frontend, Flask backend, 
                and DevOps-ready infrastructure.
              </p>
              <div className="d-flex gap-3">
                <Button as={Link} to="/products" variant="light" size="lg">
                  Shop Now <ArrowRight className="ms-2" />
                </Button>
                <Button as={Link} to="/login" variant="outline-light" size="lg">
                  Sign In
                </Button>
              </div>
            </Col>
            <Col lg={6}>
              <Carousel className="rounded-3 overflow-hidden">
                <Carousel.Item>
                  <img
                    className="d-block w-100"
                    src="https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&h=400&q=80"
                    alt="E-commerce"
                  />
                </Carousel.Item>
                <Carousel.Item>
                  <img
                    className="d-block w-100"
                    src="https://images.unsplash.com/photo-1556742044-3c52d6e88c62?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&h=400&q=80"
                    alt="Shopping"
                  />
                </Carousel.Item>
              </Carousel>
            </Col>
          </Row>
        </Container>
      </section>

      {/* System Architecture Info */}
      <Container className="mb-5">
        <h2 className="text-center mb-4">System Architecture</h2>
        <Row className="g-4">
          <Col md={3}>
            <Card className="h-100 text-center">
              <Card.Body>
                <div className="mb-3">
                  <div className="bg-info bg-opacity-10 p-3 rounded-circle d-inline-block">
                    <span className="text-info fs-4">🎯</span>
                  </div>
                </div>
                <Card.Title>API Gateway</Card.Title>
                <Card.Text>
                  Single entry point for all requests with rate limiting and load balancing
                </Card.Text>
              </Card.Body>
            </Card>
          </Col>
          <Col md={3}>
            <Card className="h-100 text-center">
              <Card.Body>
                <div className="mb-3">
                  <div className="bg-success bg-opacity-10 p-3 rounded-circle d-inline-block">
                    <span className="text-success fs-4">🔐</span>
                  </div>
                </div>
                <Card.Title>Auth Service</Card.Title>
                <Card.Text>
                  JWT-based authentication with role-based access control
                </Card.Text>
              </Card.Body>
            </Card>
          </Col>
          <Col md={3}>
            <Card className="h-100 text-center">
              <Card.Body>
                <div className="mb-3">
                  <div className="bg-warning bg-opacity-10 p-3 rounded-circle d-inline-block">
                    <span className="text-warning fs-4">📦</span>
                  </div>
                </div>
                <Card.Title>Product Service</Card.Title>
                <Card.Text>
                  Product catalog with categories, filtering, and search
                </Card.Text>
              </Card.Body>
            </Card>
          </Col>
          <Col md={3}>
            <Card className="h-100 text-center">
              <Card.Body>
                <div className="mb-3">
                  <div className="bg-danger bg-opacity-10 p-3 rounded-circle d-inline-block">
                    <span className="text-danger fs-4">🛒</span>
                  </div>
                </div>
                <Card.Title>Order Service</Card.Title>
                <Card.Text>
                  Shopping cart, orders, and payment processing
                </Card.Text>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </Container>

      {/* System Health Dashboard */}
      <SystemHealth />

      {/* Features */}
      <section className="py-5 bg-light">
        <Container>
          <h2 className="text-center mb-5">Why Choose Us</h2>
          <Row className="g-4">
            {features.map((feature, index) => (
              <Col md={3} key={index}>
                <Card className="h-100 text-center border-0 bg-transparent">
                  <Card.Body>
                    <div className="text-primary mb-3">{feature.icon}</div>
                    <Card.Title>{feature.title}</Card.Title>
                    <Card.Text>{feature.description}</Card.Text>
                  </Card.Body>
                </Card>
              </Col>
            ))}
          </Row>
        </Container>
      </section>

      {/* Featured Products */}
      <Container className="py-5">
        <div className="d-flex justify-content-between align-items-center mb-4">
          <h2>Featured Products</h2>
          <Button as={Link} to="/products" variant="outline-primary">
            View All Products <ArrowRight className="ms-2" size={16} />
          </Button>
        </div>
        
        {loading ? (
          <div className="text-center py-5">
            <div className="spinner-border text-primary" role="status">
              <span className="visually-hidden">Loading...</span>
            </div>
          </div>
        ) : (
          <Row className="g-4">
            {featuredProducts.map((product) => (
              <Col md={3} key={product.id}>
                <Card className="h-100 product-card">
                  <Card.Img 
                    variant="top" 
                    src={product.image_url || 'https://via.placeholder.com/300x200'} 
                    height={200}
                    style={{ objectFit: 'cover' }}
                  />
                  <Card.Body>
                    <Card.Title>{product.name}</Card.Title>
                    <Card.Text className="text-muted">{product.category}</Card.Text>
                    <div className="d-flex justify-content-between align-items-center">
                      <span className="h5 mb-0">${product.price}</span>
                      <Button as={Link} to={`/products/${product.id}`} variant="primary" size="sm">
                        View Details
                      </Button>
                    </div>
                  </Card.Body>
                </Card>
              </Col>
            ))}
          </Row>
        )}
      </Container>
    </div>
  );
};

export default Home;
