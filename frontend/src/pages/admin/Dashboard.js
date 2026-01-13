import React, { useState, useEffect } from 'react';
import { 
  Container, Row, Col, Card, Table, Button, Badge, 
  Spinner, Form, Pagination, Dropdown, Alert
} from 'react-bootstrap';
import { Routes, Route, Link } from 'react-router-dom';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  PieChart, Pie, Cell
} from 'recharts';
import { 
  ShoppingBag, Users, DollarSign, Package, TrendingUp, AlertCircle 
} from 'lucide-react';
import { adminService } from '../../services/api';
import { toast } from 'react-toastify';

// IMPORT the separate component files here:
import ProductsManagement from './ProductsManagement';
import UsersManagement from './UsersManagement';


// Placeholder components
// DELETE these placeholder components (or comment them out):
// const ProductsManagement = () => ( ... );
// const UsersManagement = () => ( ... );


const DashboardHome = () => {
  const [stats, setStats] = useState({
    totalOrders: 0,
    totalRevenue: 0,
    totalUsers: 0,
    totalProducts: 0,
    pendingOrders: 0
  });
  const [recentOrders, setRecentOrders] = useState([]);
  const [salesData, setSalesData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const ordersResponse = await adminService.getOrdersAdmin({ per_page: 5 });
      const statsData = ordersResponse.data.data.statistics || {};
      
      setStats({
        totalOrders: statsData.total_orders || 0,
        totalRevenue: statsData.total_revenue || 0,
        totalUsers: 0,
        totalProducts: 0,
        pendingOrders: statsData.pending_orders || 0
      });

      setRecentOrders(ordersResponse.data.data.orders || []);

      const sales = [
        { month: 'Jan', sales: 4000 },
        { month: 'Feb', sales: 3000 },
        { month: 'Mar', sales: 5000 },
        { month: 'Apr', sales: 4500 },
        { month: 'May', sales: 6000 },
        { month: 'Jun', sales: 5500 },
      ];
      setSalesData(sales);

    } catch (error) {
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: 'Total Revenue',
      value: `$${stats.totalRevenue.toLocaleString()}`,
      icon: <DollarSign size={24} />,
      color: 'primary',
      change: '+12.5%'
    },
    {
      title: 'Total Orders',
      value: stats.totalOrders,
      icon: <ShoppingBag size={24} />,
      color: 'success',
      change: '+8.2%'
    },
    {
      title: 'Total Users',
      value: stats.totalUsers,
      icon: <Users size={24} />,
      color: 'info',
      change: '+5.7%'
    },
    {
      title: 'Pending Orders',
      value: stats.pendingOrders,
      icon: <AlertCircle size={24} />,
      color: 'warning',
      change: '-3.1%'
    }
  ];

  const orderStatusColors = {
    pending: 'warning',
    processing: 'info',
    shipped: 'primary',
    delivered: 'success',
    cancelled: 'danger'
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <Spinner animation="border" variant="primary" />
        <p className="mt-3">Loading dashboard...</p>
      </div>
    );
  }

  return (
    <>
      <Row className="g-4 mb-4">
        {statCards.map((stat, index) => (
          <Col xl={3} lg={6} key={index}>
            <Card>
              <Card.Body>
                <div className="d-flex justify-content-between align-items-center">
                  <div>
                    <h6 className="text-muted mb-2">{stat.title}</h6>
                    <h3 className="mb-0">{stat.value}</h3>
                    <small className={`text-${stat.change.startsWith('+') ? 'success' : 'danger'}`}>
                      {stat.change} from last month
                    </small>
                  </div>
                  <div className={`bg-${stat.color} bg-opacity-10 p-3 rounded-circle`}>
                    <div className={`text-${stat.color}`}>
                      {stat.icon}
                    </div>
                  </div>
                </div>
              </Card.Body>
            </Card>
          </Col>
        ))}
      </Row>

      <Row className="g-4 mb-4">
        <Col lg={8}>
          <Card>
            <Card.Header>
              <h5 className="mb-0">Sales Overview</h5>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={salesData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="sales" fill="#8884d8" name="Monthly Sales" />
                </BarChart>
              </ResponsiveContainer>
            </Card.Body>
          </Card>
        </Col>
        <Col lg={4}>
          <Card>
            <Card.Header>
              <h5 className="mb-0">Order Status</h5>
            </Card.Header>
            <Card.Body>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={[
                      { name: 'Delivered', value: 40 },
                      { name: 'Processing', value: 25 },
                      { name: 'Pending', value: 20 },
                      { name: 'Shipped', value: 10 },
                      { name: 'Cancelled', value: 5 }
                    ]}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    <Cell fill="#0088FE" />
                    <Cell fill="#00C49F" />
                    <Cell fill="#FFBB28" />
                    <Cell fill="#FF8042" />
                    <Cell fill="#8884D8" />
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Card>
        <Card.Header className="d-flex justify-content-between align-items-center">
          <h5 className="mb-0">Recent Orders</h5>
          <Button as={Link} to="/admin/orders" variant="outline-primary" size="sm">
            View All
          </Button>
        </Card.Header>
        <Card.Body>
          <Table hover responsive>
            <thead>
              <tr>
                <th>Order #</th>
                <th>Customer</th>
                <th>Date</th>
                <th>Amount</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {recentOrders.map(order => (
                <tr key={order.id}>
                  <td>
                    <Link to={`/admin/orders/${order.id}`} className="text-decoration-none">
                      {order.order_number}
                    </Link>
                  </td>
                  <td>User #{order.user_id}</td>
                  <td>{new Date(order.placed_at).toLocaleDateString()}</td>
                  <td>${order.total_amount}</td>
                  <td>
                    <Badge bg={orderStatusColors[order.status] || 'secondary'}>
                      {order.status}
                    </Badge>
                  </td>
                  <td>
                    <Button as={Link} to={`/admin/orders/${order.id}`} size="sm" variant="outline-primary">
                      View
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Card.Body>
      </Card>
    </>
  );
};

const OrdersManagement = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({
    page: 1,
    per_page: 20,
    total: 0,
    pages: 0
  });
  const [filters, setFilters] = useState({
    status: '',
    date_from: '',
    date_to: ''
  });

  useEffect(() => {
    loadOrders();
  }, [pagination.page, filters]);

  const loadOrders = async () => {
    setLoading(true);
    try {
      const params = {
        page: pagination.page,
        per_page: pagination.per_page,
        ...filters
      };
      
      const response = await adminService.getOrdersAdmin(params);
      setOrders(response.data.data.orders || []);
      setPagination(response.data.data.pagination || pagination);
    } catch (error) {
      toast.error('Failed to load orders');
    } finally {
      setLoading(false);
    }
  };

  const handleStatusUpdate = async (orderId, newStatus) => {
    try {
      await adminService.updateOrderStatus(orderId, newStatus);
      toast.success('Order status updated');
      loadOrders();
    } catch (error) {
      toast.error('Failed to update order status');
    }
  };

  const orderStatusColors = {
    pending: 'warning',
    processing: 'info',
    shipped: 'primary',
    delivered: 'success',
    cancelled: 'danger',
    refunded: 'secondary'
  };

  return (
    <Card>
      <Card.Header>
        <h5 className="mb-0">Orders Management</h5>
      </Card.Header>
      <Card.Body>
        <Row className="g-3 mb-4">
          <Col md={3}>
            <Form.Select 
              value={filters.status}
              onChange={(e) => setFilters({...filters, status: e.target.value})}
            >
              <option value="">All Statuses</option>
              <option value="pending">Pending</option>
              <option value="processing">Processing</option>
              <option value="shipped">Shipped</option>
              <option value="delivered">Delivered</option>
              <option value="cancelled">Cancelled</option>
            </Form.Select>
          </Col>
          <Col md={3}>
            <Form.Control
              type="date"
              value={filters.date_from}
              onChange={(e) => setFilters({...filters, date_from: e.target.value})}
              placeholder="From Date"
            />
          </Col>
          <Col md={3}>
            <Form.Control
              type="date"
              value={filters.date_to}
              onChange={(e) => setFilters({...filters, date_to: e.target.value})}
              placeholder="To Date"
            />
          </Col>
          <Col md={3}>
            <Button variant="outline-secondary" onClick={() => {
              setFilters({ status: '', date_from: '', date_to: '' });
              setPagination({...pagination, page: 1});
            }}>
              Clear Filters
            </Button>
          </Col>
        </Row>

        {loading ? (
          <div className="text-center py-5">
            <Spinner animation="border" variant="primary" />
          </div>
        ) : (
          <Table hover responsive>
            <thead>
              <tr>
                <th>Order #</th>
                <th>Customer</th>
                <th>Date</th>
                <th>Items</th>
                <th>Amount</th>
                <th>Status</th>
                <th>Payment</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {orders.map(order => (
                <tr key={order.id}>
                  <td>
                    <Link to={`/admin/orders/${order.id}`} className="text-decoration-none">
                      {order.order_number}
                    </Link>
                  </td>
                  <td>User #{order.user_id}</td>
                  <td>{new Date(order.placed_at).toLocaleDateString()}</td>
                  <td>{order.item_count || 0}</td>
                  <td>${order.total_amount}</td>
                  <td>
                    <Badge bg={orderStatusColors[order.status] || 'secondary'}>
                      {order.status}
                    </Badge>
                  </td>
                  <td>
                    <Badge bg={order.payment_status === 'paid' ? 'success' : 'warning'}>
                      {order.payment_status}
                    </Badge>
                  </td>
                  <td>
                    <Dropdown>
                      <Dropdown.Toggle variant="outline-primary" size="sm" id="dropdown-actions">
                        Actions
                      </Dropdown.Toggle>
                      <Dropdown.Menu>
                        <Dropdown.Item as={Link} to={`/admin/orders/${order.id}`}>
                          View Details
                        </Dropdown.Item>
                        <Dropdown.Divider />
                        <Dropdown.Header>Update Status</Dropdown.Header>
                        {['processing', 'shipped', 'delivered', 'cancelled'].map(status => (
                          <Dropdown.Item 
                            key={status}
                            onClick={() => handleStatusUpdate(order.id, status)}
                            disabled={order.status === status}
                          >
                            Mark as {status}
                          </Dropdown.Item>
                        ))}
                      </Dropdown.Menu>
                    </Dropdown>
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        )}

        {pagination.pages > 1 && (
          <div className="d-flex justify-content-center mt-4">
            <Pagination>
              <Pagination.Prev 
                onClick={() => setPagination({...pagination, page: pagination.page - 1})}
                disabled={pagination.page === 1}
              />
              {[...Array(Math.min(5, pagination.pages))].map((_, idx) => {
                const pageNum = idx + 1;
                return (
                  <Pagination.Item
                    key={pageNum}
                    active={pageNum === pagination.page}
                    onClick={() => setPagination({...pagination, page: pageNum})}
                  >
                    {pageNum}
                  </Pagination.Item>
                );
              })}
              <Pagination.Next 
                onClick={() => setPagination({...pagination, page: pagination.page + 1})}
                disabled={pagination.page === pagination.pages}
              />
            </Pagination>
          </div>
        )}
      </Card.Body>
    </Card>
  );
};

const AdminDashboard = () => {
  return (
    <Container fluid className="py-4">
      <h1 className="mb-4">Admin Dashboard</h1>
      <Routes>
        <Route path="/" element={<DashboardHome />} />
        <Route path="/orders" element={<OrdersManagement />} />
        <Route path="/products" element={<ProductsManagement />} />
        <Route path="/users" element={<UsersManagement />} />
      </Routes>
    </Container>
  );
};

export default AdminDashboard;
