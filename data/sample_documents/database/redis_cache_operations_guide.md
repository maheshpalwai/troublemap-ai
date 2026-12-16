
# Redis Cache Operations Guide

**Document ID:** REDIS-001  
**Category:** Database and Caching  
**Version:** 1.0  
**Owner:** Platform Engineering Team  
**Last Updated:** 2026-11-21  
**Status:** Active (Simulated Company Documentation)

---

## 1. Purpose

This document describes how Nexora Cloud uses Redis for caching and how engineers should investigate common cache-related failures.

Redis is used to reduce repeated database queries and improve application response times.

Redis is a supporting dependency. The application must not assume that cached data is always available or correct.

## 2. Redis Environment

Nexora Cloud uses Redis 7.

| Property | Configuration |
|---|---|
| Technology | Redis |
| Version | 7 |
| Deployment | Kubernetes |
| Primary Usage | Application caching |
| Connection Protocol | TCP |
| Default Port | 6379 |
| Data Persistence | Not relied upon for application cache recovery |
| Monitoring | Prometheus and Grafana |

The application connects to Redis through its configured internal service endpoint.

Actual hostnames, credentials, and environment-specific settings are managed through deployment configuration and secrets.

## 3. How Caching Works

The API uses Redis to temporarily store frequently accessed data.

Typical request flow:

1. The API receives a request.
2. The application checks Redis for the requested data.
3. If the data exists, Redis returns the cached value.
4. If the data does not exist, the application retrieves the data from PostgreSQL.
5. The application stores the retrieved result in Redis.
6. The response is returned to the client.

This is commonly called the cache-aside pattern.

### Cache Hit

A requested key exists in Redis and its value is returned.

Expected benefit:
- Reduced database queries.
- Lower response latency.
- Improved database resource utilization.

### Cache Miss

A requested key does not exist.

The application retrieves the data from PostgreSQL and may populate Redis for subsequent requests.

A cache miss is not necessarily an error.

## 4. Cache Key and Expiration Practices

Cache entries should have clearly defined keys and expiration policies.

Recommended practices:

- Use consistent key naming.
- Set expiration times for temporary data.
- Avoid storing sensitive information unnecessarily.
- Invalidate cached data when relevant source data changes.
- Avoid caching data without understanding its freshness requirements.

An expired key is removed according to Redis expiration behavior.

A missing key should normally be handled by the application's cache-miss logic.

## 5. Common Redis Problems

### 5.1 Redis Connection Failure

**Symptoms:**
- Application logs contain Redis connection errors.
- Cache requests fail.
- API response latency increases.
- Some requests may fail if Redis is a required dependency for that operation.

**Investigation:**
1. Check Redis pod status.
2. Verify Redis service availability.
3. Inspect application connection errors.
4. Check network connectivity and configured service endpoint.
5. Review recent deployment or configuration changes.

Do not assume that every API 503 error is caused by Redis.

### 5.2 High Redis Memory Usage

**Symptoms:**
- Redis memory utilization increases.
- Cache writes may fail.
- Eviction activity increases.
- Application performance may become inconsistent.

**Investigation:**
1. Review Redis memory utilization.
2. Inspect key growth patterns.
3. Check configured memory limits and eviction policy.
4. Review recent changes to cache usage.
5. Identify unusually large or frequently created keys.

Do not increase memory limits without checking infrastructure capacity and ownership approval.

### 5.3 High Cache Miss Rate

**Symptoms:**
- Increased PostgreSQL query volume.
- Higher API response latency.
- Reduced cache hit ratio.

**Possible explanations:**
- Expired keys.
- Cache invalidation occurring too frequently.
- Incorrect key generation.
- Recent cache flush.
- Application changes affecting cache usage.

**Investigation:**
Compare cache hit and miss metrics with PostgreSQL query volume and API latency.

A high cache miss rate does not automatically indicate a Redis failure.

### 5.4 Stale Cached Data

**Symptoms:**
- Users receive outdated information.
- PostgreSQL contains newer values than API responses.
- Data appears inconsistent across requests.

**Investigation:**
1. Identify the affected cache key.
2. Verify the corresponding PostgreSQL record.
3. Check the key's expiration policy.
4. Review cache invalidation behavior.
5. Inspect recent application changes.

Confirm the source-of-truth data before modifying or invalidating cache entries.

### 5.5 Redis Performance Degradation

**Symptoms:**
- Redis command latency increases.
- API response times increase.
- Redis-related timeouts appear in application logs.

**Investigation:**
- Review Redis latency metrics.
- Inspect memory utilization.
- Check Redis pod resource utilization.
- Correlate Redis latency with API and database metrics.
- Review recent traffic changes.

## 6. Application Resilience

Applications should handle cache failures deliberately.

Recommended behavior:

- Use connection timeouts.
- Handle Redis connection exceptions.
- Avoid unlimited retry loops.
- Apply bounded retries where appropriate.
- Use database fallback only when the operation and system capacity permit it.
- Log cache failures with useful context.
- Avoid exposing internal connection details to users.

Fallback to PostgreSQL may increase database load. Before enabling or relying on fallback behavior, verify that PostgreSQL has sufficient capacity.

## 7. Monitoring

Use Prometheus and Grafana to monitor:

| Metric | Why It Matters |
|---|---|
| Redis memory usage | Detect memory pressure |
| Cache hit ratio | Measure cache effectiveness |
| Cache miss rate | Identify increased database fallback |
| Redis command latency | Detect performance degradation |
| Connection count | Identify connection pressure |
| Redis availability | Detect service outages |
| Eviction activity | Identify memory-related key removal |

Correlate Redis metrics with API latency, PostgreSQL activity, and application logs.

Refer to MON-001 for monitoring procedures.

## 8. Operational Safety

The following actions require appropriate authorization:

- Restarting Redis workloads.
- Flushing cache data.
- Changing memory limits.
- Modifying eviction policies.
- Changing production connection settings.
- Deleting cache keys at scale.

A cache flush may cause a large increase in PostgreSQL traffic because previously cached data must be retrieved again.

Do not flush Redis as a first troubleshooting step.

## 9. Troubleshooting Decision Guide

| Observation | Investigation Direction |
|---|---|
| Redis unavailable | Check pod, service, network, and connection errors |
| High Redis memory | Inspect memory usage, key growth, and eviction |
| High cache misses | Check expiration, invalidation, and key generation |
| Stale API responses | Compare Redis values with PostgreSQL records |
| Redis latency elevated | Inspect resource utilization and command latency |
| PostgreSQL load increases | Correlate cache misses and database query volume |

These observations indicate investigation directions, not confirmed root causes.

## 10. Related Documents

- NEX-ARCH-001 — System Architecture
- DB-001 — PostgreSQL Operations Guide
- API-001 — API Error Troubleshooting Guide
- MON-001 — Monitoring and Alerting Guide
- SOP-001 — Operational Troubleshooting and Escalation SOP

---

**End of Document**
