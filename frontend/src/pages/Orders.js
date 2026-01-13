import React from 'react';
import { Container, Card, Button, Alert } from 'react-bootstrap';
import { Package } from 'lucide-react';

const Orders = () => {
  return (
    <Container className="py-5">
      <Card className="text-center py-5">
        <Card.Body>
          <Package size={64} className="text-primary mb-3" />
          <h2>My Orders</h2>
          <p className="text-muted">Order history will be displayed here</p>
          <Alert variant="info">
            This page would show:
            <ul className="text-start mt-2">
              <li>Order history with dates</li>
              <li>Order status tracking</li>
              <li>Order details and items</li>
              <li>Download invoices</li>
            </ul>
          </Alert>
          <Button variant="primary" href="/products">
            Continue Shopping
          </Button>
        </Card.Body>
      </Card>
    </Container>
  );
};

export default Orders;
