import React from 'react';
import { Container, Card, Button, Alert } from 'react-bootstrap';
import { User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const Profile = () => {
  const { user } = useAuth();

  return (
    <Container className="py-5">
      <Card className="text-center py-5">
        <Card.Body>
          <User size={64} className="text-primary mb-3" />
          <h2>My Profile</h2>
          <p className="text-muted">Profile management will be here</p>
          
          {user && (
            <Alert variant="info" className="text-start">
              <h5>User Information</h5>
              <p><strong>Username:</strong> {user.username}</p>
              <p><strong>Email:</strong> {user.email}</p>
              <p><strong>Role:</strong> {user.role}</p>
              <p><strong>Member Since:</strong> {new Date(user.created_at).toLocaleDateString()}</p>
            </Alert>
          )}
          
          <Alert variant="info">
            This page would include:
            <ul className="text-start mt-2">
              <li>Profile editing</li>
              <li>Password change</li>
              <li>Account settings</li>
              <li>Notification preferences</li>
            </ul>
          </Alert>
          
          <Button variant="primary" href="/">
            Back to Home
          </Button>
        </Card.Body>
      </Card>
    </Container>
  );
};

export default Profile;
