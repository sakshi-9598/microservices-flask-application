import React from 'react';
import { Container, Row, Col } from 'react-bootstrap';
import { Link } from 'react-router-dom';
import { Heart, Github, Mail, Phone, MapPin, Code, Cpu, Database, Globe } from 'lucide-react';
import './Footer.css'; // We'll create this

const Footer = () => {
  const currentYear = new Date().getFullYear();

  const services = [
    { name: 'API Gateway', icon: <Globe size={16} />, color: 'primary' },
    { name: 'Auth Service', icon: <Cpu size={16} />, color: 'success' },
    { name: 'Product Service', icon: <Database size={16} />, color: 'warning' },
    { name: 'Order Service', icon: <Code size={16} />, color: 'info' },
  ];

  return (
    <footer className="footer bg-dark text-white mt-auto">
      <Container className="py-5">
        <Row className="g-4">
          <Col lg={3} md={6}>
            <div className="footer-brand mb-3">
              <h4 className="fw-bold">
                <span className="text-primary">Three</span>Tier
                <span className="text-warning">Shop</span>
              </h4>
            </div>
            <p className="text-muted mb-3">
              A complete microservices e-commerce platform built for DevOps learning. 
              Experience the power of distributed systems.
            </p>
            <div className="social-links">
              <a href="https://github.com" className="text-muted me-3">
                <Github size={20} />
              </a>
              <a href="mailto:info@example.com" className="text-muted">
                <Mail size={20} />
              </a>
            </div>
          </Col>

          <Col lg={3} md={6}>
            <h5 className="mb-4">Services</h5>
            <ul className="list-unstyled">
              {services.map((service, index) => (
                <li key={index} className="mb-2">
                  <Link to="/" className="text-muted text-decoration-none d-flex align-items-center">
                    <span className={`me-2 text-${service.color}`}>{service.icon}</span>
                    {service.name}
                  </Link>
                </li>
              ))}
            </ul>
          </Col>

          <Col lg={3} md={6}>
            <h5 className="mb-4">Quick Links</h5>
            <ul className="list-unstyled">
              <li className="mb-2">
                <Link to="/" className="text-muted text-decoration-none">
                  Home
                </Link>
              </li>
              <li className="mb-2">
                <Link to="/products" className="text-muted text-decoration-none">
                  Products
                </Link>
              </li>
              <li className="mb-2">
                <Link to="/login" className="text-muted text-decoration-none">
                  Login
                </Link>
              </li>
              <li className="mb-2">
                <Link to="/register" className="text-muted text-decoration-none">
                  Register
                </Link>
              </li>
              <li className="mb-2">
                <Link to="/cart" className="text-muted text-decoration-none">
                  Shopping Cart
                </Link>
              </li>
            </ul>
          </Col>

          <Col lg={3} md={6}>
            <h5 className="mb-4">Contact Info</h5>
            <ul className="list-unstyled">
              <li className="mb-3 d-flex align-items-center">
                <MapPin size={16} className="text-primary me-2" />
                <span className="text-muted">Bangalore, India</span>
              </li>
              <li className="mb-3 d-flex align-items-center">
                <Phone size={16} className="text-primary me-2" />
                <span className="text-muted">+91 9876543210</span>
              </li>
              <li className="mb-3 d-flex align-items-center">
                <Mail size={16} className="text-primary me-2" />
                <span className="text-muted">info@threetier.shop</span>
              </li>
            </ul>
          </Col>
        </Row>

        <hr className="my-4 border-secondary" />

        <Row className="align-items-center">
          <Col md={6}>
            <p className="mb-0 text-muted">
              &copy; {currentYear} ThreeTierShop. Built with{' '}
              <Heart size={16} className="text-danger d-inline" /> for DevOps Learning.
            </p>
          </Col>
          <Col md={6} className="text-md-end">
            <p className="mb-0 text-muted">
              <small>
                Powered by React, Flask, Docker & Kubernetes
              </small>
            </p>
          </Col>
        </Row>
      </Container>
    </footer>
  );
};

export default Footer;
