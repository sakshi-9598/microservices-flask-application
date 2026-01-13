# 🚀 Microservices E‑Commerce Platform (3‑Tier Architecture)

> **Author:** Sakshi  
> **Role:** DevOps Engineer  
> **Stack:** React • Flask • MySQL • Redis • Docker • API Gateway  

This repository contains a **production‑style microservices e‑commerce application** built to understand **real‑world backend architecture, service isolation, networking, and DevOps workflows**.

The focus of this project is **architecture + DevOps**, not just coding.

---

## 🧱 High‑Level Architecture

```
Frontend (React)
        |
        ▼
API Gateway (Flask)
        |
        ▼
------------------------------------------------
| Auth Service | Product Service | Order Service |
------------------------------------------------
        |
        ▼
MySQL (Multiple DBs) + Redis
```

### Why this architecture?
- Clear **separation of concerns**
- Independent scaling of services
- Cloud & Kubernetes ready
- Mirrors real production systems

---

## 📁 Repository Structure

```
root/
├── frontend/            # React frontend
├── api-gateway/         # API Gateway (entry point)
├── auth-service/        # Authentication & users
├── product-service/     # Product catalog
├── order-service/       # Cart, orders, payments
├── docker-compose.yml   # Orchestration
├── .gitignore
└── README.md
```

Each backend service is a **separate microservice** with:
- its own Dockerfile
- its own database
- its own `.env` file

---

## 🔐 Environment Configuration

### Important
Real `.env` files are **NOT committed** for security.

Each service contains:
```
.env.example   ✅ committed
.env           ❌ ignored
```

### Example (`auth-service/.env.example`)
```env
FLASK_ENV=development
SECRET_KEY=CHANGE_ME

DATABASE_URL=mysql+pymysql://flask_user:password@mysql:3306/auth_db

REDIS_HOST=redis
REDIS_PORT=6379

JWT_SECRET_KEY=CHANGE_ME
DEBUG=true
```

---

## 🐳 Docker & Docker Compose

All services run via **Docker Compose**.

### Start entire system
```bash
docker compose up -d --build
```

### Stop system
```bash
docker compose down
```

### Services exposed
| Service | URL |
|------|-----|
| Frontend | http://localhost:83 |
| API Gateway | http://localhost:5000 |
| Auth Service | http://localhost:5001 |
| Product Service | http://localhost:5002 |
| Order Service | http://localhost:5003 |

---

## 🧩 Services Overview

### 🔑 Auth Service
- User registration & login
- JWT access & refresh tokens
- Role‑based access (user/admin)
- Session tracking
- Token revocation

### 📦 Product Service
- Product catalog
- Categories & brands
- Search & filtering
- Reviews & ratings
- Admin‑only product management

### 🛒 Order Service
- Shopping cart
- Checkout flow
- Order lifecycle
- Payment simulation
- Admin order management

### 🌐 API Gateway
- Single entry point
- Request routing
- Rate limiting
- Centralized auth verification
- Service health checks

### 🖥️ Frontend (React)
- Uses **API Gateway only**
- Axios with auth interceptors
- Environment‑based configuration
- Production‑ready structure

---

## 🧠 DevOps Concepts Demonstrated

- Microservices architecture
- API Gateway pattern
- Stateless services
- Redis for caching & rate limiting
- MySQL database per service
- Docker networking
- Secure config handling
- `.env.example` best practices

---

## 🔒 Security Best Practices Used

- No secrets in GitHub
- `.env` files ignored
- JWT‑based authentication
- Rate limiting via Redis
- Service‑to‑service communication over internal Docker network

---

## 🎯 Who Is This Project For?

- DevOps Engineers
- Backend Developers
- Microservices learners
- Docker & Kubernetes aspirants
- Interview preparation (system design + DevOps)

---

## 📌 Final Note

> **This project is intentionally designed like a real company backend.**

It is not optimized for tutorials —  
it is optimized for **understanding production systems**.

---

### ✨ Maintained by
**Sakshi**  
DevOps Engineer  
🚀 Docker • Microservices • Cloud‑Native Systems
