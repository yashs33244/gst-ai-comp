# DevKit - Python FastAPI Template

A world-class, production-ready development kit with FastAPI backend, featuring authentication, payments, observability, and complete AWS infrastructure.

## 🚀 Features

### Authentication & Users
- ✅ OAuth2 providers (Google, GitHub, Apple, Microsoft, Twitter)
- ✅ Email/password authentication with bcrypt
- ✅ Email verification & password reset
- ✅ 2FA with TOTP (Time-based One-Time Password)
- ✅ JWT access & refresh tokens
- ✅ Account lockout after failed attempts
- ✅ Rate limiting

### Payments
- ✅ Stripe integration (subscriptions & one-time payments)
- ✅ PayPal support
- ✅ Webhook handler with signature verification
- ✅ Idempotency keys
- ✅ Payment history & invoices

### Database
- ✅ SQLAlchemy ORM with async support
- ✅ Alembic migrations
- ✅ PostgreSQL with connection pooling
- ✅ Database seeds & fixtures

### Observability
- ✅ Structured logging with Structlog
- ✅ Prometheus metrics
- ✅ Grafana dashboards
- ✅ OpenTelemetry tracing with Jaeger
- ✅ Health checks

### Security
- ✅ Security headers (CSP, HSTS, X-Frame-Options, etc.)
- ✅ Rate limiting with Redis
- ✅ Input validation with Pydantic
- ✅ CORS configuration
- ✅ Secrets management (AWS Secrets Manager/Vault)

### Background Jobs
- ✅ Celery with Redis
- ✅ Flower dashboard
- ✅ Email queue
- ✅ Payment processing jobs

### Infrastructure
- ✅ Docker & Docker Compose
- ✅ Kubernetes manifests
- ✅ Helm charts
- ✅ Terraform modules (AWS VPC, RDS, ElastiCache, ECS, S3, CloudFront)
- ✅ GitHub Actions CI/CD pipelines

### Developer Experience
- ✅ VS Code Dev Container
- ✅ Makefile commands
- ✅ Hot reload
- ✅ Comprehensive tests
- ✅ API documentation (OpenAPI/Swagger)

## 📋 Requirements

- Python 3.11+
- Poetry
- Docker & Docker Compose
- PostgreSQL 16
- Redis 7

## 🏁 Quick Start

### 1. Bootstrap

```bash
make bootstrap
```

This will:
- Start PostgreSQL and Redis
- Install Python dependencies
- Run database migrations

### 2. Start Development Server

```bash
make dev
```

The API will be available at:
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Flower Dashboard: http://localhost:5555
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001
- Jaeger: http://localhost:16686
- Mailpit: http://localhost:8025

### 3. Environment Variables

Copy `.env.example` to `.env` and configure:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/devkit
REDIS_URL=redis://localhost:6379
JWT_SECRET=your-secret-key
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
# ... see ENV_VARIABLES.md for complete list
```

## 🧪 Testing

```bash
make test
```

## 📦 Deployment

### Using Docker

```bash
docker build -t devkit-fastapi:latest backend/
docker run -p 8000:8000 devkit-fastapi:latest
```

### Using Kubernetes

```bash
kubectl apply -f infrastructure/k8s/
```

### Using Helm

```bash
helm install devkit infrastructure/helm/devkit -f values-prod.yaml
```

### Using Terraform

```bash
cd infrastructure/terraform/environments/prod
terraform init
terraform plan
terraform apply
```

## 📚 Documentation

- [API Documentation](http://localhost:8000/docs) - Auto-generated OpenAPI docs
- [Architecture](./docs/ARCHITECTURE.md) - System design and patterns
- [Environment Variables](./ENV_VARIABLES.md) - Complete configuration reference

## 🛠️ Development

### Database Migrations

```bash
# Create migration
cd backend && poetry run alembic revision --autogenerate -m "description"

# Run migrations
make db-migrate

# Reset database
make db-reset
```

### Code Quality

```bash
# Format code
make format

# Run linters
make lint
```

## 📊 Monitoring & Observability

### Metrics
- Access Prometheus at http://localhost:9090
- View Grafana dashboards at http://localhost:3001 (admin/admin)

### Tracing
- View distributed traces at http://localhost:16686

### Logs
- Structured JSON logs with correlation IDs
- View logs: `docker-compose logs -f backend`

## 🚢 CI/CD

GitHub Actions pipelines included for:
- Linting & type checking
- Unit & integration tests
- Docker image builds
- Deployments to dev/staging/prod
- Database migrations

## 🔒 Security

- All passwords hashed with bcrypt
- JWT tokens with expiration
- Rate limiting on all endpoints
- CORS properly configured
- Security headers enforced
- Input validation with Pydantic
- SQL injection protection with SQLAlchemy
- Secrets stored in AWS Secrets Manager

## 📝 License

MIT

## 🤝 Contributing

Pull requests welcome!

