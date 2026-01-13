from datetime import datetime, timedelta
from shared.database import db
import bcrypt
import jwt
from shared.config import get_config

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user')  # user, admin, moderator
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tokens = db.relationship('Token', backref='user', lazy=True, cascade='all, delete-orphan')
    sessions = db.relationship('Session', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def generate_token(self, token_type='access'):
        """Generate JWT token"""
        config = get_config()
        
        expires_delta = timedelta(
            seconds=config.JWT_ACCESS_TOKEN_EXPIRES if token_type == 'access' 
            else config.JWT_REFRESH_TOKEN_EXPIRES
        )
        
        payload = {
            'user_id': self.id,
            'username': self.username,
            'role': self.role,
            'type': token_type,
            'exp': datetime.utcnow() + expires_delta,
            'iat': datetime.utcnow()
        }
        
        token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm='HS256')
        
        # Store token in database
        db_token = Token(
            user_id=self.id,
            token=token,
            token_type=token_type,
            expires_at=datetime.utcnow() + expires_delta
        )
        db.session.add(db_token)
        
        return token
    
    def to_dict(self):
        """Serialize user data"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

class Token(db.Model):
    __tablename__ = 'tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Change from Text to String with length for MySQL compatibility
    token = db.Column(db.String(500), nullable=False, index=True)  # Changed from Text
    
    token_type = db.Column(db.String(20), default='access')  # access, refresh
    is_revoked = db.Column(db.Boolean, default=False)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def is_valid(self):
        """Check if token is still valid"""
        return not self.is_revoked and self.expires_at > datetime.utcnow()
    
    def revoke(self):
        """Revoke token"""
        self.is_revoked = True

class Session(db.Model):
    __tablename__ = 'sessions'
    
    # Change from String(128) to String with appropriate length
    id = db.Column(db.String(64), primary_key=True)  # Changed from 128
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def is_valid(self):
        """Check if session is still valid"""
        return self.expires_at > datetime.utcnow()
    
    def refresh(self):
        """Refresh session expiration"""
        self.expires_at = datetime.utcnow() + timedelta(days=7)
        self.last_activity = datetime.utcnow()