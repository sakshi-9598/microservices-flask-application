import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { Navbar as BSNavbar, Nav, Container, NavDropdown, Badge, Button } from 'react-bootstrap';
import { ShoppingCart, User, Package, LogOut, Settings, Home, Grid, List, Shield } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useCart } from '../../context/CartContext';
import './Navbar.css';

const Navbar = () => {
  const { user, logout, isAuthenticated, isAdmin } = useAuth();
  const { cart } = useCart();
  const navigate = useNavigate();
  const location = useLocation();
  
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const cartItemCount = cart?.items?.reduce((total, item) => total + item.quantity, 0) || 0;

  // Don't render until mounted (avoid hydration mismatch)
  if (!mounted) {
    return null;
  }

  return (
    <BSNavbar bg="dark" variant="dark" expand="lg" sticky="top" className="shadow-sm">
      <Container>
        <BSNavbar.Brand as={Link} to="/" className="d-flex align-items-center fw-bold">
          <Package className="me-2" size={28} />
          <span className="brand-text">
            <span className="text-primary">Three</span>Tier
            <span className="text-warning">Shop</span>
          </span>
        </BSNavbar.Brand>
        
        <BSNavbar.Toggle aria-controls="navbar-nav" />
        <BSNavbar.Collapse id="navbar-nav">
          <Nav className="me-auto">
            <Nav.Link as={Link} to="/" className="d-flex align-items-center">
              <Home size={18} className="me-1" />
              Home
            </Nav.Link>
            <Nav.Link as={Link} to="/products" className="d-flex align-items-center">
              <Grid size={18} className="me-1" />
              Products
            </Nav.Link>
            {isAuthenticated && (
              <Nav.Link as={Link} to="/orders" className="d-flex align-items-center">
                <List size={18} className="me-1" />
                My Orders
              </Nav.Link>
            )}
            {isAdmin && (
              <NavDropdown 
                title={
                  <span className="d-flex align-items-center">
                    <Shield size={18} className="me-1" />
                    Admin
                  </span>
                } 
                id="admin-dropdown"
                className="admin-dropdown"
              >
                <NavDropdown.Item as={Link} to="/admin" className="d-flex align-items-center">
                  <Settings size={16} className="me-2" />
                  Dashboard
                </NavDropdown.Item>
                <NavDropdown.Item as={Link} to="/admin/products" className="d-flex align-items-center">
                  <Package size={16} className="me-2" />
                  Products
                </NavDropdown.Item>
                <NavDropdown.Item as={Link} to="/admin/users" className="d-flex align-items-center">
                  <User size={16} className="me-2" />
                  Users
                </NavDropdown.Item>
              </NavDropdown>
            )}
          </Nav>
          
          <Nav className="align-items-center">
            {isAuthenticated && (
              <Nav.Link as={Link} to="/cart" className="position-relative mx-2">
                <Button variant="outline-light" className="position-relative">
                  <ShoppingCart size={20} />
                  {cartItemCount > 0 && (
                    <Badge 
                      pill 
                      bg="danger" 
                      className="position-absolute top-0 start-100 translate-middle"
                      style={{ fontSize: '0.7rem' }}
                    >
                      {cartItemCount}
                    </Badge>
                  )}
                </Button>
              </Nav.Link>
            )}
            
            {isAuthenticated ? (
              <NavDropdown 
                title={
                  <span className="d-flex align-items-center">
                    <User size={20} className="me-1" />
                    <span className="d-none d-md-inline">{user?.username || 'User'}</span>
                  </span>
                } 
                align="end"
                className="user-dropdown"
              >
                <NavDropdown.Item as={Link} to="/profile" className="d-flex align-items-center">
                  <Settings size={16} className="me-2" />
                  Profile
                </NavDropdown.Item>
                <NavDropdown.Divider />
                <NavDropdown.Item onClick={handleLogout} className="d-flex align-items-center text-danger">
                  <LogOut size={16} className="me-2" />
                  Logout
                </NavDropdown.Item>
              </NavDropdown>
            ) : (
              <div className="d-flex gap-2">
                <Button as={Link} to="/login" variant="outline-light" size="sm">
                  Login
                </Button>
                <Button as={Link} to="/register" variant="primary" size="sm">
                  Register
                </Button>
              </div>
            )}
          </Nav>
        </BSNavbar.Collapse>
      </Container>
    </BSNavbar>
  );
};

export default Navbar;