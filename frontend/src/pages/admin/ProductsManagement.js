import React from 'react';
import { Card, Button } from 'react-bootstrap';
import { Link } from 'react-router-dom';

const ProductsManagement = () => {
  return (
    <Card>
      <Card.Header>
        <h5 className="mb-0">Products Management</h5>
      </Card.Header>
      <Card.Body>
        <p>Products management interface will be implemented here.</p>
        <Button as={Link} to="/admin" variant="outline-primary">
          Back to Dashboard
        </Button>
      </Card.Body>
    </Card>
  );
};

export default ProductsManagement;
