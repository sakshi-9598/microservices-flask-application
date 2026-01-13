import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db
from models import Product, Category, Brand

def seed_products():
    with app.app_context():
        print("🌱 Seeding sample products...")
        
        # Create categories
        categories = [
            Category(name="Electronics", slug="electronics", description="Electronic devices and gadgets"),
            Category(name="Books", slug="books", description="Books and literature"),
            Category(name="Clothing", slug="clothing", description="Apparel and fashion"),
            Category(name="Home & Kitchen", slug="home-kitchen", description="Home appliances and kitchenware"),
        ]
        
        for category in categories:
            db.session.add(category)
        db.session.commit()
        print(f"✅ Created {len(categories)} categories")
        
        # Create brands
        brands = [
            Brand(name="TechCorp", slug="techcorp", description="Technology corporation"),
            Brand(name="BookHouse", slug="bookhouse", description="Publishing house"),
            Brand(name="FashionHub", slug="fashionhub", description="Fashion brand"),
            Brand(name="HomeEssentials", slug="homeessentials", description="Home essentials brand"),
        ]
        
        for brand in brands:
            db.session.add(brand)
        db.session.commit()
        print(f"✅ Created {len(brands)} brands")
        
        # Create sample products
        products = [
            {
                "name": "Laptop Pro",
                "slug": "laptop-pro",
                "description": "High-performance laptop with 16GB RAM, 512GB SSD",
                "price": 1299.99,
                "quantity": 25,
                "category_id": 1,
                "brand_id": 1,
                "image_url": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
                "is_featured": True,
                "is_active": True
            },
            {
                "name": "Wireless Headphones",
                "slug": "wireless-headphones",
                "description": "Noise-cancelling wireless headphones",
                "price": 199.99,
                "quantity": 50,
                "category_id": 1,
                "brand_id": 1,
                "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?ixlib=rb-1.2.1&auto=format&fit=crop&w-800&q=80",
                "is_featured": True,
                "is_active": True
            },
            {
                "name": "Smartphone X",
                "slug": "smartphone-x",
                "description": "Latest smartphone with advanced camera",
                "price": 899.99,
                "quantity": 30,
                "category_id": 1,
                "brand_id": 1,
                "image_url": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
                "is_featured": True,
                "is_active": True
            },
            {
                "name": "Docker & Kubernetes Guide",
                "slug": "docker-kubernetes-guide",
                "description": "Complete guide to containerization and orchestration",
                "price": 49.99,
                "quantity": 100,
                "category_id": 2,
                "brand_id": 2,
                "image_url": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
                "is_featured": True,
                "is_active": True
            },
            {
                "name": "Python Programming Book",
                "slug": "python-programming-book",
                "description": "Learn Python programming from scratch",
                "price": 39.99,
                "quantity": 75,
                "category_id": 2,
                "brand_id": 2,
                "image_url": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
                "is_featured": False,
                "is_active": True
            },
            {
                "name": "T-Shirt - DevOps",
                "slug": "t-shirt-devops",
                "description": "Comfortable cotton t-shirt with DevOps logo",
                "price": 24.99,
                "quantity": 200,
                "category_id": 3,
                "brand_id": 3,
                "image_url": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
                "is_featured": True,
                "is_active": True
            },
            {
                "name": "Coffee Mug",
                "slug": "coffee-mug",
                "description": "Ceramic coffee mug for developers",
                "price": 14.99,
                "quantity": 150,
                "category_id": 4,
                "brand_id": 4,
                "image_url": "https://images.unsplash.com/photo-1514228742587-6b1558fcf93a?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
                "is_featured": False,
                "is_active": True
            },
            {
                "name": "Bluetooth Speaker",
                "slug": "bluetooth-speaker",
                "description": "Portable Bluetooth speaker with great sound",
                "price": 79.99,
                "quantity": 40,
                "category_id": 1,
                "brand_id": 1,
                "image_url": "https://images.unsplash.com/photo-1546435770-a3e426bf472b?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
                "is_featured": True,
                "is_active": True
            }
        ]
        
        for product_data in products:
            product = Product(**product_data)
            db.session.add(product)
        
        db.session.commit()
        print(f"✅ Created {len(products)} products")
        print("🎉 Database seeded successfully!")

if __name__ == '__main__':
    seed_products()