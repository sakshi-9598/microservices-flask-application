CREATE DATABASE IF NOT EXISTS auth_db;
CREATE DATABASE IF NOT EXISTS products_db;
CREATE DATABASE IF NOT EXISTS orders_db;

CREATE USER IF NOT EXISTS 'flask_user'@'%' IDENTIFIED BY 'password123';

GRANT ALL PRIVILEGES ON auth_db.* TO 'flask_user'@'%';
GRANT ALL PRIVILEGES ON products_db.* TO 'flask_user'@'%';
GRANT ALL PRIVILEGES ON orders_db.* TO 'flask_user'@'%';

FLUSH PRIVILEGES;

