import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Badge, Spinner } from 'react-bootstrap';
import { Activity, CheckCircle, XCircle } from 'lucide-react';
import api from '../../services/api';

const SystemHealth = () => {
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const checkHealth = async () => {
    try {
      const response = await api.get('/health');
      setHealth(response.data.data);
    } catch (error) {
      console.error('Health check failed:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Card className="mb-4">
        <Card.Body className="text-center py-5">
          <Spinner animation="border" variant="primary" />
          <p className="mt-3">Checking system health...</p>
        </Card.Body>
      </Card>
    );
  }

  if (!health) {
    return (
      <Card className="mb-4">
        <Card.Body className="text-center py-5">
          <XCircle size={48} className="text-danger mb-3" />
          <h5>Health check unavailable</h5>
          <p className="text-muted">Unable to retrieve system health status</p>
        </Card.Body>
      </Card>
    );
  }

  const services = health.services || {};

  return (
    <Card className="mb-4">
      <Card.Header className="d-flex align-items-center">
        <Activity className="me-2" size={20} />
        <span className="fw-bold">System Health Dashboard</span>
        <Badge bg={health.status === 'healthy' ? 'success' : 'danger'} className="ms-auto">
          {health.status}
        </Badge>
      </Card.Header>
      <Card.Body>
        <Row className="g-3">
          {Object.entries(services).map(([name, info]) => (
            <Col md={6} lg={3} key={name}>
              <Card className="h-100">
                <Card.Body>
                  <div className="d-flex justify-content-between align-items-center mb-3">
                    <h6 className="mb-0 text-capitalize">{name} Service</h6>
                    {info.status === 'healthy' ? (
                      <CheckCircle size={20} className="text-success" />
                    ) : (
                      <XCircle size={20} className="text-danger" />
                    )}
                  </div>
                  <div className="small text-muted">
                    Status: <Badge bg={info.status === 'healthy' ? 'success' : 'danger'}>
                      {info.status}
                    </Badge>
                  </div>
                  {info.response_time && (
                    <div className="small text-muted">
                      Response: {info.response_time.toFixed(3)}s
                    </div>
                  )}
                  {info.error && (
                    <div className="small text-danger mt-2">
                      Error: {info.error}
                    </div>
                  )}
                </Card.Body>
              </Card>
            </Col>
          ))}
        </Row>
      </Card.Body>
    </Card>
  );
};

export default SystemHealth;
