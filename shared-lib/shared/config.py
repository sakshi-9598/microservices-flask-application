import os
from dotenv import load_dotenv
from functools import lru_cache
from pathlib import Path

class BaseConfig:
    """Base configuration that loads from service-specific .env"""
    
    def __init__(self):
        # Try to load from service directory first
        service_env = Path.cwd() / '.env'
        if service_env.exists():
            load_dotenv(service_env)
        else:
            # Fallback to shared .env if exists
            shared_env = Path(__file__).parent.parent / '.env'
            if shared_env.exists():
                load_dotenv(shared_env)
        
        self.SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
        self.DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
        
        # Redis
        self.REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
        self.REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
        self.REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', '')
        
        # Service URLs (with fallbacks for local development)
        self.SERVICE_REGISTRY = {
            'auth': os.getenv('AUTH_SERVICE_URL', 'http://localhost:5001'),
            'products': os.getenv('PRODUCT_SERVICE_URL', 'http://localhost:5002'),
            'orders': os.getenv('ORDER_SERVICE_URL', 'http://localhost:5003'),
            'gateway': os.getenv('GATEWAY_URL', 'http://localhost:5000')
        }
        
        # Database URLs
        self.DATABASE_URLS = {
            'auth': os.getenv('DATABASE_URL') or os.getenv('AUTH_DB_URL', 'mysql+pymysql://flask_user:password123@localhost:3306/auth_db'),
            'products': os.getenv('DATABASE_URL') or os.getenv('PRODUCTS_DB_URL', 'mysql+pymysql://flask_user:password123@localhost:3306/products_db'),
            'orders': os.getenv('DATABASE_URL') or os.getenv('ORDERS_DB_URL', 'mysql+pymysql://flask_user:password123@localhost:3306/orders_db')
        }
        
        # JWT
        self.JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
        self.JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600))
        self.JWT_REFRESH_TOKEN_EXPIRES = int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 604800))
        
        # Rate limiting
        self.RATELIMIT_ENABLED = os.getenv('RATELIMIT_ENABLED', 'True').lower() == 'true'
        self.RATELIMIT_STORAGE_URL = f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

class AuthConfig(BaseConfig):
    """Auth service specific configuration"""
    def __init__(self):
        super().__init__()
        # Auth-specific settings
        self.BCRYPT_LOG_ROUNDS = int(os.getenv('BCRYPT_LOG_ROUNDS', 12))
        self.SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 86400))
        self.ALLOW_REGISTRATION = os.getenv('ALLOW_REGISTRATION', 'True').lower() == 'true'

class ProductConfig(BaseConfig):
    """Product service specific configuration"""
    def __init__(self):
        super().__init__()
        # Product-specific settings
        self.MAX_PRODUCTS_PER_PAGE = int(os.getenv('MAX_PRODUCTS_PER_PAGE', 100))
        self.DEFAULT_PRODUCTS_PER_PAGE = int(os.getenv('DEFAULT_PRODUCTS_PER_PAGE', 20))
        self.ALLOW_GUEST_BROWSING = os.getenv('ALLOW_GUEST_BROWSING', 'True').lower() == 'true'

class OrderConfig(BaseConfig):
    """Order service specific configuration"""
    def __init__(self):
        super().__init__()
        # Order-specific settings
        self.ORDER_NUMBER_PREFIX = os.getenv('ORDER_NUMBER_PREFIX', 'ORD')
        self.DEFAULT_SHIPPING_COST = float(os.getenv('DEFAULT_SHIPPING_COST', 5.00))
        self.DEFAULT_TAX_RATE = float(os.getenv('DEFAULT_TAX_RATE', 0.08))
        self.ORDER_EXPIRY_HOURS = int(os.getenv('ORDER_EXPIRY_HOURS', 24))

class GatewayConfig(BaseConfig):
    """Gateway specific configuration"""
    def __init__(self):
        super().__init__()
        # Gateway-specific settings
        self.MAX_REQUESTS_PER_HOUR = int(os.getenv('MAX_REQUESTS_PER_HOUR', 1000))
        self.TIMEOUT_SECONDS = int(os.getenv('TIMEOUT_SECONDS', 30))
        self.ENABLE_CIRCUIT_BREAKER = os.getenv('ENABLE_CIRCUIT_BREAKER', 'True').lower() == 'true'

@lru_cache()
def get_config(service_type='base', env='development'):
    """Get configuration based on service type and environment"""
    config_map = {
        'auth': AuthConfig,
        'products': ProductConfig,
        'orders': OrderConfig,
        'gateway': GatewayConfig,
        'base': BaseConfig
    }
    
    config_class = config_map.get(service_type, BaseConfig)
    config = config_class()
    
    # Apply environment-specific overrides
    if env == 'production':
        config.DEBUG = False
        # Add production-specific overrides here
    
    return config