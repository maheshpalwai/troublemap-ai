
# Incident Postmortem: Database Connection Pool Saturation

**Document ID:** INC-002  
**Incident ID:** INC-2026-021  
**Category:** Database Incident  
**Severity:** SEV-2  
**Environment:** Production  
**Incident Date:** 2026-11-24  
**Owner:** Database Operations and Backend Engineering  
**Status:** Resolved (Simulated Company Incident)

---

## 1. Incident Summary

Nexora Cloud experienced increased API latency and intermittent request failures because application instances exhausted their available PostgreSQL connection pools.

The database remained available, but API instances could not obtain connections quickly enough to process incoming requests.

The incident affected database-dependent API operations.

## 2. Customer Impact

- Some API requests experienced increased response times.
- Some requests failed after waiting for database connections.
- Endpoints requiring database access were affected more heavily.
- Cached responses and operations not requiring PostgreSQL were less affected.

No evidence indicated database data corruption.

## 3. Symptoms Observed

The engineering team observed:

- Increased API response latency.
- Database connection acquisition timeouts.
- High connection utilization across API instances.
- Increased HTTP 500 and 504 responses.
- PostgreSQL remained reachable and operational.

The initial investigation considered a database outage, but subsequent checks showed that PostgreSQL itself was available.

## 4. Timeline

All timestamps are illustrative UTC records.

| Time | Event |
|---|---|
| 09:10 | API latency began increasing |
| 09:14 | Database connection timeout errors appeared |
| 09:18 | Monitoring alert triggered |
| 09:25 | Backend and database teams began investigation |
| 09:32 | PostgreSQL availability was confirmed |
| 09:40 | Connection pool saturation was identified |
| 09:52 | Increased application traffic was correlated with connection demand |
| 10:05 | Application connection usage was reduced through an approved mitigation |
| 10:20 | API latency and error rates began recovering |
| 10:35 | Service health was verified |

## 5. Root Cause

The primary cause was PostgreSQL connection pool saturation across API instances.

Nexora Cloud's API configuration specifies a maximum connection pool size of 20 per instance.

During the incident, increased concurrent database-dependent requests caused application instances to use most of their available connections.

Requests waiting for connections exceeded the configured connection acquisition timeout of 5 seconds.

This resulted in connection acquisition failures and increased API errors.

PostgreSQL was available. The incident was caused by insufficient available application connection capacity under the observed workload, not by PostgreSQL being offline.

## 6. Contributing Factors

- Increased concurrent API traffic.
- High demand for database-dependent operations.
- Connection acquisition timeouts.
- Insufficient early warning for connection pool saturation.
- Limited visibility into connection utilization at the application-instance level.

The investigation did not establish a database server failure.

## 7. Resolution

The engineering team:

1. Confirmed PostgreSQL availability.
2. Inspected connection utilization across API instances.
3. Identified saturated application connection pools.
4. Applied an approved application-level mitigation to reduce concurrent database connection demand.
5. Monitored connection utilization and API latency.
6. Verified that affected endpoints recovered.

No database restart or production database configuration increase was required.

## 8. Corrective and Preventive Actions

| Action | Purpose |
|---|---|
| Improve connection pool utilization monitoring | Detect saturation earlier |
| Review database-heavy API operations | Reduce unnecessary concurrent queries |
| Investigate slow query patterns | Reduce connection holding time |
| Review application concurrency settings | Control connection demand |
| Improve connection timeout alerting | Detect failures sooner |
| Document total connection capacity | Prevent unsafe pool increases |

## 9. Important Technical Findings

The API connection pool has a configured maximum of 20 connections per instance.

For five API instances, the theoretical maximum application pool capacity is:

5 × 20 = 100 connections.

This does not represent the entire PostgreSQL connection capacity. Other services, administrative connections, and background workloads may also consume database connections.

Increasing the pool size without checking PostgreSQL's connection limits can make the problem worse.

Connection pool saturation and database unavailability are different failure conditions.

## 10. Lessons Learned

- A reachable database can still be overwhelmed by application connection demand.
- Connection acquisition timeouts should be monitored.
- API latency and database connection utilization should be investigated together.
- Slow queries can increase the time connections remain occupied.
- Pool size changes must account for all application instances and other database consumers.
- A database restart is not an appropriate first response to every connection timeout.

## 11. Related Documents

- NEX-ARCH-001 — System Architecture
- DB-001 — PostgreSQL Operations Guide
- API-001 — API Error Troubleshooting Guide
- MON-001 — Monitoring and Alerting Guide
- REDIS-001 — Redis Cache Operations Guide
- SOP-001 — Operational Troubleshooting and Escalation SOP
- INC-001 — API 503 Incident Postmortem

---

**End of Document**
