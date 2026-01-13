import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card, Button, Form, InputGroup, Spinner, Pagination } from 'react-bootstrap';
import { Search, Filter, ShoppingCart, Star } from 'lucide-react';
import { Link } from 'react-router-dom';
import { productService } from '../services/api';
import { useCart } from '../context/CartContext';
import { toast } from 'react-toastify';

const Products = () => {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');
  const [pagination, setPagination] = useState({
    page: 1,
    per_page: 12,
    total: 0,
    pages: 0
  });
  
  const { addToCart } = useCart();

  useEffect(() => {
    loadProducts();
    loadCategories();
  }, [pagination.page, selectedCategory, sortBy, sortOrder]);

  const loadProducts = async () => {
    setLoading(true);
    try {
      const params = {
        page: pagination.page,
        per_page: pagination.per_page,
        category: selectedCategory || undefined,
        sort_by: sortBy,
        sort_order: sortOrder
      };

      if (searchQuery) {
        params.q = searchQuery;
      }

      const response = await productService.getProducts(params);
      setProducts(response.data.data.products || []);
      setPagination(response.data.data.pagination || pagination);
    } catch (error) {
      toast.error('Failed to load products');
      console.error('Error loading products:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadCategories = async () => {
    try {
      const response = await productService.getCategories();
      setCategories(response.data.data.categories || []);
    } catch (error) {
      console.error('Error loading categories:', error);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    setPagination(prev => ({ ...prev, page: 1 }));
    loadProducts();
  };

  const handleAddToCart = async (product) => {
    try {
      await addToCart(product.id, 1);
      toast.success(`${product.name} added to cart`);
    } catch (error) {
      toast.error('Failed to add to cart');
    }
  };

  const handlePageChange = (page) => {
    setPagination(prev => ({ ...prev, page }));
  };

  return (
    <Container className="py-4">
      <h1 className="mb-4">Products</h1>
      
      {/* Search and Filter */}
      <Card className="mb-4">
        <Card.Body>
          <Row className="g-3">
            <Col md={6}>
              <Form onSubmit={handleSearch}>
                <InputGroup>
                  <InputGroup.Text>
                    <Search size={20} />
                  </InputGroup.Text>
                  <Form.Control
                    placeholder="Search products..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                  <Button variant="primary" type="submit">
                    Search
                  </Button>
                </InputGroup>
              </Form>
            </Col>
            
            <Col md={3}>
              <Form.Select 
                value={selectedCategory}
                onChange={(e) => {
                  setSelectedCategory(e.target.value);
                  setPagination(prev => ({ ...prev, page: 1 }));
                }}
              >
                <option value="">All Categories</option>
                {categories.map(category => (
                  <option key={category.id} value={category.id}>
                    {category.name} ({category.product_count || 0})
                  </option>
                ))}
              </Form.Select>
            </Col>
            
            <Col md={3}>
              <Form.Select 
                value={`${sortBy}_${sortOrder}`}
                onChange={(e) => {
                  const [sortBy, sortOrder] = e.target.value.split('_');
                  setSortBy(sortBy);
                  setSortOrder(sortOrder);
                }}
              >
                <option value="created_at_desc">Newest First</option>
                <option value="created_at_asc">Oldest First</option>
                <option value="price_asc">Price: Low to High</option>
                <option value="price_desc">Price: High to Low</option>
                <option value="name_asc">Name: A to Z</option>
                <option value="name_desc">Name: Z to A</option>
              </Form.Select>
            </Col>
          </Row>
        </Card.Body>
      </Card>

      {/* Products Grid */}
      {loading ? (
        <div className="text-center py-5">
          <Spinner animation="border" variant="primary" />
          <p className="mt-3">Loading products...</p>
        </div>
      ) : products.length === 0 ? (
        <div className="text-center py-5">
          <Filter size={48} className="text-muted mb-3" />
          <h4>No products found</h4>
          <p className="text-muted">Try different search criteria</p>
        </div>
      ) : (
        <>
          <Row className="g-4">
            {products.map(product => (
              <Col key={product.id} lg={3} md={4} sm={6}>
                <Card className="h-100 product-card shadow-sm">
                  <div className="position-relative">
                    <Card.Img
                      variant="top"
                      src={product.image_url || 'https://via.placeholder.com/300x200'}
                      height={200}
                      style={{ objectFit: 'cover' }}
                    />
                    {product.is_featured && (
                      <div className="position-absolute top-0 end-0 m-2">
                        <span className="badge bg-warning">Featured</span>
                      </div>
                    )}
                  </div>
                  <Card.Body className="d-flex flex-column">
                    <Card.Title className="mb-2">
                      <Link to={`/products/${product.id}`} className="text-decoration-none text-dark">
                        {product.name}
                      </Link>
                    </Card.Title>
                    <Card.Text className="text-muted small mb-2">
                      {product.category}
                    </Card.Text>
                    <Card.Text className="flex-grow-1">
                      {product.description?.substring(0, 100)}...
                    </Card.Text>
                    <div className="mt-auto">
                      <div className="d-flex justify-content-between align-items-center mb-3">
                        <span className="h4 mb-0 text-primary">${product.price}</span>
                        <div className="d-flex align-items-center">
                          <Star size={16} className="text-warning me-1" />
                          <small className="text-muted">4.5</small>
                        </div>
                      </div>
                      <div className="d-grid gap-2">
                        <Button 
                          variant="outline-primary" 
                          as={Link} 
                          to={`/products/${product.id}`}
                        >
                          View Details
                        </Button>
                        <Button 
                          variant="primary"
                          onClick={() => handleAddToCart(product)}
                        >
                          <ShoppingCart size={18} className="me-2" />
                          Add to Cart
                        </Button>
                      </div>
                    </div>
                  </Card.Body>
                </Card>
              </Col>
            ))}
          </Row>

          {/* Pagination */}
          {pagination.pages > 1 && (
            <div className="d-flex justify-content-center mt-5">
              <Pagination>
                <Pagination.First 
                  onClick={() => handlePageChange(1)} 
                  disabled={pagination.page === 1}
                />
                <Pagination.Prev 
                  onClick={() => handlePageChange(pagination.page - 1)} 
                  disabled={pagination.page === 1}
                />
                
                {[...Array(pagination.pages)].map((_, idx) => {
                  const pageNum = idx + 1;
                  if (
                    pageNum === 1 || 
                    pageNum === pagination.pages || 
                    (pageNum >= pagination.page - 2 && pageNum <= pagination.page + 2)
                  ) {
                    return (
                      <Pagination.Item
                        key={pageNum}
                        active={pageNum === pagination.page}
                        onClick={() => handlePageChange(pageNum)}
                      >
                        {pageNum}
                      </Pagination.Item>
                    );
                  } else if (
                    pageNum === pagination.page - 3 || 
                    pageNum === pagination.page + 3
                  ) {
                    return <Pagination.Ellipsis key={pageNum} />;
                  }
                  return null;
                })}
                
                <Pagination.Next 
                  onClick={() => handlePageChange(pagination.page + 1)} 
                  disabled={pagination.page === pagination.pages}
                />
                <Pagination.Last 
                  onClick={() => handlePageChange(pagination.pages)} 
                  disabled={pagination.page === pagination.pages}
                />
              </Pagination>
            </div>
          )}
        </>
      )}
    </Container>
  );
};

export default Products;
