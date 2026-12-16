
# Incident Postmortem: Kubernetes Memory Pressure and API Pod Restarts

**Document ID:** INC-004  
**Incident ID:** INC-2026-034  
**Category:** Infrastructure Incident  
**Severity:** SEV-2  
**Environment:** Production  
**Incident Date:** 2026-12-02  
**Owner:** DevOps and Backend Engineering  
**Status:** Resolved (Simulated Company Incident)

---

## 1. Incident Summary

Nexora Cloud experienced intermittent API failures after several Kubernetes API pods began restarting because of memory pressure.

The affected containers exceeded their configured memory limits and were terminated by Kubernetes.

The reduced number of healthy API instances caused increased request latency and intermittent HTTP 503 responses.

## 2. Customer Impact

- Some API requests failed intermittently.
- API response latency increased.
- Requests handled by healthy instances continued working.
- Some users experienced temporary service interruptions.

The incident did not result in confirmed PostgreSQL data corruption.

## 3. Symptoms Observed

The engineering team observed:

- Increased API pod restart counts.
- Kubernetes container termination events indicating `OOMKilled`.
- Memory utilization approaching configured container limits.
- Reduced available API replicas.
- Increased API latency and intermittent HTTP 503 responses.
- No evidence of PostgreSQL connection pool saturation.

## 4. Timeline

All timestamps are illustrative UTC records.

| Time | Event |
|---|---|
| 11:20 | API memory utilization began increasing |
| 11:28 | First API container terminated due to memory limit |
| 11:35 | API pod restart count increased |
| 11:40 | Monitoring detected reduced healthy API replicas |
| 11:48 | HTTP 503 responses increased |
| 11:55 | DevOps and backend teams began investigation |
| 12:08 | OOMKilled events and memory pressure were confirmed |
| 12:20 | Resource-intensive application workload was identified |
| 12:35 | Approved mitigation reduced memory pressure |
| 12:50 | API replicas recovered |
| 13:05 | API latency and error rates returned to normal |

## 5. Root Cause

The primary cause was excessive memory consumption by an API application workload.

The affected containers exceeded their configured Kubernetes memory limits.

Kubernetes terminated the containers, resulting in repeated pod restarts and reduced API availability.

The remaining healthy API instances received a larger share of incoming requests, contributing to increased latency and intermittent HTTP 503 responses.

## 6. Contributing Factors

- Memory consumption increased during a resource-intensive workload.
- Memory utilization alerts did not provide sufficient early warning.
- Application memory usage had not been adequately profiled under the observed workload.
- Reduced API replica availability increased load on remaining instances.

The investigation did not identify PostgreSQL connection pool saturation as the cause.

## 7. Resolution

The engineering team:

1. Inspected Kubernetes pod status and restart history.
2. Confirmed container termination events with `OOMKilled` status.
3. Reviewed memory utilization and application logs.
4. Identified the resource-intensive workload.
5. Applied an approved mitigation to reduce memory pressure.
6. Verified that API pods remained healthy.
7. Monitored API latency, error rates, and replica availability.

No PostgreSQL restart or connection pool configuration change was required.

## 8. Corrective and Preventive Actions

| Action | Purpose |
|---|---|
| Improve container memory monitoring | Detect memory pressure earlier |
| Review application memory usage | Identify memory-intensive operations |
| Perform workload profiling | Understand memory consumption patterns |
| Review Kubernetes resource requests and limits | Improve resource allocation |
| Add alerts for repeated OOMKilled events | Detect container instability |
| Test resource-intensive workloads | Identify issues before production deployment |

Resource limits must be reviewed against actual workload requirements and infrastructure capacity.

## 9. Important Technical Findings

Kubernetes containers can be terminated when they exceed their configured memory limits.

An `OOMKilled` event indicates that a container was terminated because of an out-of-memory condition.

Pod restarts can reduce the number of healthy application instances.

A high restart count alone does not establish the root cause. Engineers should inspect container termination reasons, logs, resource metrics, and Kubernetes events.

HTTP 503 can occur when too few healthy API instances remain available.

However, HTTP 503 does not automatically indicate memory pressure.

Memory pressure, readiness failures, database connection pool saturation, and upstream dependency failures require different investigation paths.

## 10. Lessons Learned

- Container memory utilization should be monitored continuously.
- OOMKilled events should be correlated with application workload activity.
- Pod restart counts are symptoms, not complete root-cause explanations.
- Resource limits should be based on measured workload behavior.
- Reduced replica availability can affect API reliability.
- Increasing memory limits without understanding the workload may only delay recurrence.

## 11. Related Documents

- NEX-ARCH-001 — System Architecture
- DEPLOY-001 — Production Deployment Runbook
- API-001 — API Error Troubleshooting Guide
- MON-001 — Monitoring and Alerting Guide
- SOP-001 — Operational Troubleshooting and Escalation SOP
- INC-001 — API 503 Incident Postmortem
- INC-002 — Database Connection Pool Saturation Incident

---

**End of Document**
