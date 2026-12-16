
# Nexora Cloud — PostgreSQL Operations Guide

**Document ID:** DB-001  
**Category:** Database  
**Version:** 1.0  
**Owner:** Database Engineering Team  
**Last Updated:** 2026-11-24  
**Status:** Active  
**Classification:** Internal Technical Documentation

---

## 1. Purpose

This document describes PostgreSQL operations, database connectivity, connection pool management, monitoring and troubleshooting procedures for the Nexora Cloud production environment.

It is intended for backend engineers, database administrators and Platform Engineering personnel.

For the overall infrastructure architecture, refer to `NEX-ARCH-001 — System Architecture`.

## 2. Database Architecture

Nexora Cloud uses PostgreSQL 16 as its primary relational database.

The database stores:

- User account information.
- Authentication metadata.
- Business workflow records.
- Transaction metadata.
- Application configuration.
- Background job records.

The FastAPI backend and authentication service communicate with PostgreSQL through internal Kubernetes networking.

The background worker also accesses PostgreSQL to retrieve and update job information.

## 3. Database Connectivity Configuration

The application uses environment-based configuration.

| Configuration | Purpose |
|---|---|
| `DATABASE_HOST` | PostgreSQL hostname |
| `DATABASE_PORT` | PostgreSQL port |
| `DATABASE_NAME` | Database name |
| `DATABASE_USER` | Database username |
| `DATABASE_PASSWORD` | Database password |
| `DATABASE_POOL_SIZE` | Maximum pooled connections |
| `DATABASE_TIMEOUT` | Connection timeout |

Documented defaults:

- PostgreSQL port: 5432.
- API connection pool size: 20 per API instance.
- Connection timeout: 5 seconds.

Production credentials must be obtained through the approved secrets management process.

Never store database passwords in source code or commit them to Git.

## 4. Connection Pool Management

The FastAPI application uses connection pooling to reuse database connections.

This reduces the overhead of establishing a new database connection for every request.

Each API instance has a configured maximum pool size of 20 connections.

The total potential number of API connections depends on the number of running instances.

For example:

If 5 API instances are running, their combined configured maximum pool capacity is 100 connections.

Database administrators must ensure that PostgreSQL has sufficient connection capacity for all application services and operational workloads.

### Connection Pool Saturation

Connection pool saturation occurs when all available connections are occupied and additional requests cannot obtain a connection.

Common symptoms:

- Slow API responses.
- Database connection timeout errors.
- Increased HTTP 5xx responses.
- Requests waiting for available connections.
- Increased application latency.

Investigation:

1. Check the number of active API instances.
2. Inspect database connection utilization.
3. Review application connection pool metrics.
4. Identify long-running database queries.
5. Check for connections that remain open longer than expected.
6. Review recent traffic increases.

Do not increase the pool size without checking the PostgreSQL connection limit and overall workload.

## 5. Database Health Monitoring

The following metrics should be monitored:

| Metric | Purpose |
|---|---|
| Active connections | Current database usage |
| Maximum connections | Configured connection capacity |
| Connection utilization | Capacity consumption |
| Query execution time | Query performance |
| Transaction duration | Long-running transactions |
| Deadlocks | Conflicting database operations |
| Database CPU | Processing utilization |
| Storage utilization | Available disk capacity |
| Replication lag | Replica synchronization delay, if applicable |

Prometheus collects available database and application metrics.

Grafana provides dashboards for operational monitoring.

Refer to `MON-001 — Monitoring and Alerting Guide`.

## 6. Common Database Problems

### Scenario A: Connection Timeout

Symptoms:

- Application reports connection timeout.
- API requests become slow or fail.
- Database-dependent endpoints return errors.

Potential causes:

- PostgreSQL is unavailable.
- Network connectivity problems.
- Connection pool exhaustion.
- Incorrect connection configuration.
- Database connection limit reached.

Troubleshooting:

1. Verify PostgreSQL service availability.
2. Check database host and port configuration.
3. Inspect active database connections.
4. Review API connection pool utilization.
5. Check PostgreSQL connection limits.
6. Inspect application logs for connection errors.

### Scenario B: Slow Database Queries

Symptoms:

- API response times increase.
- Database CPU utilization increases.
- Certain endpoints become consistently slow.

Potential causes:

- Missing database indexes.
- Inefficient SQL queries.
- Large table scans.
- Lock contention.
- Increased data volume.

Troubleshooting:

1. Identify slow queries.
2. Inspect query execution plans.
3. Review index usage.
4. Check database CPU utilization.
5. Inspect long-running transactions.
6. Compare query performance with previous observations.

Do not create or remove production indexes without an approved database change procedure.

### Scenario C: Too Many Connections

Symptoms:

- New connections are rejected.
- Applications report remaining connection slots are unavailable.
- Database connection utilization approaches its configured limit.

Potential causes:

- Too many API instances.
- Excessive connection pool configuration.
- Connections not being released.
- Background worker connection growth.
- Unexpected traffic spikes.

Troubleshooting:

1. Check PostgreSQL active connections.
2. Identify connections by application and database user.
3. Compare active connections with configured capacity.
4. Review connection pool settings.
5. Inspect application connection lifecycle.
6. Escalate to Database Engineering if capacity changes are required.

### Scenario D: Database Unavailable

Symptoms:

- Multiple application services fail database operations.
- API requests return server errors.
- Authentication operations requiring database access fail.
- Background jobs cannot update their records.

Troubleshooting:

1. Verify PostgreSQL availability.
2. Check database service health.
3. Inspect database logs.
4. Verify network connectivity from application workloads.
5. Check infrastructure alerts.
6. Escalate to Database Engineering.

Do not restart production database services without authorization.

## 7. Database Change Management

All schema changes must be managed through reviewed database migrations.

Requirements:

- Migrations must be tested in development and staging.
- Changes must be reviewed for application compatibility.
- Destructive changes require explicit approval.
- Backup and recovery considerations must be reviewed.
- Migration failures must be escalated to Database Engineering.

Application rollback does not guarantee database schema rollback.

Refer to `DEPLOY-001 — Production Deployment Runbook`.

## 8. Backup and Recovery

Production database backups are managed by the Database Engineering Team.

Recovery procedures must follow the approved backup and disaster recovery policy.

Before attempting database recovery:

1. Identify the affected database.
2. Determine the incident scope.
3. Identify the latest valid backup.
4. Confirm recovery requirements.
5. Obtain approval from the database owner.

Do not attempt destructive recovery operations without authorization.

## 9. Escalation

| Condition | Escalation Team |
|---|---|
| Connection pool saturation | Database Engineering |
| Database unavailable | Database Engineering and Platform Engineering |
| Slow query performance | Database Engineering |
| Migration failure | Database Engineering |
| Network connectivity failure | Cloud Operations |
| Application connection leaks | Backend Engineering |

Include relevant application logs, PostgreSQL metrics, affected service names and observed timestamps when escalating.

## 10. Related Documentation

- `NEX-ARCH-001` — System Architecture
- `DEPLOY-001` — Production Deployment Runbook
- `API-001` — API Error Handling and Troubleshooting
- `MON-001` — Monitoring and Alerting Guide
- `INC-001` — Production Incident: API 503 Errors

## 11. Ownership and Maintenance

The Database Engineering Team owns this document.

Review it whenever database architecture, connection management or operational recovery procedures change.
