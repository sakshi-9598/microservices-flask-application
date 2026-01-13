from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import declarative_base
import redis
import logging

logger = logging.getLogger(__name__)

# SQLAlchemy setup
db = SQLAlchemy()
Base = declarative_base()

# Redis client
redis_client = None

def init_database(app, service_name='default'):
    """Initialize database for a specific service"""
    from shared.config import get_config
    
    config = get_config(app.config.get('ENV', 'development'))
    
    # Set database URI based on service
    db_url = config.DATABASE_URLS.get(service_name)
    if db_url:
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        app.config['SQLALCHEMY_POOL_RECYCLE'] = 299
        app.config['SQLALCHEMY_POOL_SIZE'] = 20
        app.config['SQLALCHEMY_MAX_OVERFLOW'] = 0
        
        db.init_app(app)
        
        with app.app_context():
            db.create_all()
        logger.info(f"✅ Database initialized for {service_name}")
    else:
        logger.warning(f"No database configured for {service_name}")

def init_redis(app):
    """Initialize Redis connection"""
    from shared.config import get_config
    
    config = get_config(app.config.get('ENV', 'development'))
    global redis_client
    
    try:
        if config.REDIS_PASSWORD:
            redis_client = redis.Redis(
                host=config.REDIS_HOST,
                port=config.REDIS_PORT,
                password=config.REDIS_PASSWORD,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
        else:
            redis_client = redis.Redis(
                host=config.REDIS_HOST,
                port=config.REDIS_PORT,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
        
        # Test connection
        redis_client.ping()
        logger.info("✅ Redis connected successfully")
        
    except redis.ConnectionError as e:
        logger.error(f"❌ Redis connection failed: {e}")
        redis_client = None
    
    return redis_client

def get_redis():
    """Get Redis client instance"""
    global redis_client
    return redis_client