
# Nexora Cloud — System Architecture

**Document ID:** NEX-ARCH-001  
**Category:** Infrastructure  
**Version:** 1.0  
**Owner:** Platform Engineering Team  
**Last Updated:** 2026-11-20  
**Status:** Active  
**Classification:** Internal Technical Documentation

---

## 1. Purpose

This document describes the architecture of the Nexora Cloud application, including its major services, infrastructure components, communication paths and operational dependencies.

It serves as the primary technical reference for engineers, DevOps personnel and support teams troubleshooting application and infrastructure issues.

## 2. System Overview

Nexora Cloud is a cloud-hosted SaaS application that provides business workflow management through a web interface and REST API.

The application uses a microservices-oriented architecture deployed on AWS infrastructure using Kubernetes.

The major components are:

1. Web Application
2. API Gateway
3. Authentication Service
4. Application Backend
5. PostgreSQL Database
6. Redis Cache
7. Background Worker
8. Monitoring and Logging Infrastructure

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Backend | Python 3.11, FastAPI |
| API Gateway | NGINX Ingress Controller |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Containerization | Docker |
| Orchestration | Kubernetes |
| Cloud Provider | AWS |
| Container Registry | Amazon ECR |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus |
| Dashboards | Grafana |
| Logging | Fluent Bit and Elasticsearch |
| Authentication | OAuth 2.0 and JWT |

## 4. Infrastructure Architecture

The production environment runs inside an AWS VPC.

The infrastructure contains the following logical layers:

### 4.1 Traffic Layer

External requests enter through the AWS Application Load Balancer.

The load balancer forwards traffic to the NGINX Ingress Controller running inside the Kubernetes cluster.

The ingress controller routes requests to the appropriate application service.

### 4.2 Application Layer

The Kubernetes cluster runs the following workloads:

- `frontend-deployment`: Serves the React application.
- `api-deployment`: Runs the FastAPI application.
- `auth-deployment`: Handles authentication and token validation.
- `worker-deployment`: Processes asynchronous background jobs.

The API application communicates with PostgreSQL and Redis through internal Kubernetes services.

### 4.3 Data Layer

**PostgreSQL**

Stores application data, user information, workflow records and transaction metadata.

**Redis**

Provides caching and temporary storage for frequently accessed application data.

**Database connection configuration:**

- Maximum connection pool size: 20 per API instance.
- Connection timeout: 5 seconds.
- Database health checks are performed before accepting application traffic.

These are the documented application defaults. Actual production settings may differ.

## 5. Request Lifecycle

A typical user request follows this sequence:

1. The user accesses the web application.
2. The frontend sends an HTTP request to the API.
3. The AWS Application Load Balancer receives the request.
4. NGINX Ingress routes the request to the FastAPI service.
5. Authentication middleware validates the user's JWT.
6. The API executes the required business logic.
7. Data is retrieved from PostgreSQL or Redis.
8. The API returns a response to the frontend.

Background operations are submitted to the worker service instead of being executed within the request lifecycle.

## 6. Service Dependencies

| Service | Depends On |
|---|---|
| Frontend | API Gateway |
| API | Authentication, PostgreSQL, Redis |
| Authentication | PostgreSQL |
| Background Worker | PostgreSQL, Redis |
| API Gateway | Kubernetes application services |
| Monitoring | Application metrics and infrastructure metrics |

A failure in a dependent service may affect the availability of its upstream services.

For example:

- PostgreSQL unavailability can prevent API operations requiring database access.
- Redis unavailability can affect cache-dependent operations.
- Authentication failures can prevent users from accessing protected API endpoints.
- Ingress failures can make otherwise healthy application services unreachable externally.

## 7. Health Checks

The FastAPI application exposes the following endpoints:

| Endpoint | Purpose |
|---|---|
| `/health` | Basic application health |
| `/ready` | Indicates whether the application can accept traffic |
| `/metrics` | Exposes Prometheus metrics |

Kubernetes uses readiness and liveness probes to manage application containers.

A successful liveness check does not necessarily mean that all external dependencies are healthy.

## 8. Deployment Environments

Nexora Cloud maintains three environments:

| Environment | Purpose |
|---|---|
| Development | Local development and integration |
| Staging | Pre-production validation |
| Production | Live customer traffic |

Application changes must pass staging validation before production deployment.

## 9. Deployment Process

The standard deployment process is:

1. Developer merges approved changes into the main branch.
2. GitHub Actions executes automated tests.
3. Docker builds the application image.
4. The image is pushed to Amazon ECR.
5. Kubernetes deployment manifests are updated.
6. The new application version is rolled out.
7. Health checks and monitoring dashboards are reviewed.

Production deployments are managed by the Platform Engineering Team.

Detailed procedures are documented in:

`DEPLOY-001 — Production Deployment Runbook`

## 10. Monitoring and Observability

Prometheus collects infrastructure and application metrics.

Grafana provides dashboards for:

- API request rate
- API response latency
- HTTP error rate
- CPU and memory utilization
- PostgreSQL connection usage
- Redis availability
- Kubernetes pod health

Application logs are collected through Fluent Bit and forwarded to Elasticsearch.

Engineers should correlate application logs, infrastructure metrics and deployment history when investigating incidents.

## 11. Common Failure Relationships

| Symptom | Potential Area to Investigate |
|---|---|
| HTTP 503 responses | Ingress, API pods, readiness probes |
| HTTP 401 responses | Authentication, JWT validation |
| Slow API responses | Database queries, cache, resource utilization |
| Database connection errors | PostgreSQL availability, connection pool |
| Missing background results | Worker health, Redis, job processing |
| Pods restarting repeatedly | Application logs, resource limits, health probes |

These are investigation starting points, not confirmed root causes.

## 12. Related Documentation

The following documents provide detailed operational procedures:

- `DEPLOY-001` — Production Deployment Runbook
- `DB-001` — PostgreSQL Operations Guide
- `API-001` — API Error Handling and Troubleshooting
- `AUTH-001` — Authentication and JWT Troubleshooting
- `MON-001` — Monitoring and Alerting Guide
- `INC-001` — Production Incident: API 503 Errors

## 13. Ownership and Maintenance

The Platform Engineering Team owns this document.

Architecture changes must be reflected in this document following approval and implementation.

Engineers should verify the latest version before using architecture information during incident response.
