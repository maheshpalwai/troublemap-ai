
# Nexora Cloud — Monitoring and Alerting Guide

**Document ID:** MON-001  
**Category:** Monitoring  
**Version:** 1.0  
**Owner:** Platform Engineering Team  
**Last Updated:** 2026-11-27  
**Status:** Active  
**Classification:** Internal Technical Documentation

---

## 1. Purpose

This document describes the monitoring, logging and alerting infrastructure used by Nexora Cloud.

It provides operational guidance for detecting service degradation, investigating production incidents and identifying potential infrastructure failures.

The monitoring stack consists of:

- Prometheus for metrics collection.
- Grafana for dashboards and visualization.
- Fluent Bit for log collection.
- Elasticsearch for centralized log storage and search.

For overall infrastructure architecture, refer to `NEX-ARCH-001 — System Architecture`.

## 2. Observability Architecture

Nexora Cloud uses three primary observability signals:

### 2.1 Metrics

Metrics provide numerical measurements of application and infrastructure behavior over time.

Prometheus collects metrics from instrumented application services and infrastructure exporters.

### 2.2 Logs

Logs provide detailed records of application events, errors and operational activity.

Fluent Bit collects container logs and forwards them to Elasticsearch.

### 2.3 Alerts

Alerts identify conditions that require investigation or operational intervention.

Alert conditions are evaluated using configured monitoring rules.

Grafana provides dashboards and visualization for monitoring operational health.

## 3. Monitoring Components

| Component | Responsibility |
|---|---|
| Prometheus | Metrics collection and querying |
| Grafana | Dashboards and visualization |
| Fluent Bit | Log collection and forwarding |
| Elasticsearch | Centralized log storage and search |
| Kubernetes | Container and workload health information |

## 4. Key Application Metrics

### 4.1 HTTP Request Rate

Measures the number of HTTP requests received over time.

An unexpected increase may indicate traffic spikes, automated retries or abnormal client behavior.

### 4.2 HTTP Error Rate

Measures the proportion of unsuccessful HTTP responses.

An increase in HTTP 5xx responses may indicate application failures, dependency problems or infrastructure issues.

### 4.3 API Latency

Measures the time taken to process API requests.

Monitor average latency and percentile measurements such as P95 and P99.

Increased latency may be associated with slow database queries, resource contention or external dependency delays.

### 4.4 CPU Utilization

Measures application container CPU consumption.

High CPU utilization may indicate increased processing demand or inefficient application behavior.

### 4.5 Memory Utilization

Measures application memory consumption.

Sustained memory pressure may result in container termination or Kubernetes OOMKilled events.

## 5. Infrastructure Metrics

Monitor the following infrastructure signals:

| Metric | Purpose |
|---|---|
| Pod readiness | Application availability |
| Pod restarts | Container instability |
| CPU utilization | Compute resource consumption |
| Memory utilization | Memory pressure |
| Node health | Kubernetes worker availability |
| Database connections | PostgreSQL connection capacity |
| Redis availability | Cache service health |
| Disk utilization | Storage capacity |

## 6. Recommended Alert Conditions

The following are initial operational alert thresholds for the Nexora Cloud environment. They are illustrative defaults and should be calibrated against actual production baselines.

| Alert | Initial Condition | Severity |
|---|---|---|
| High API error rate | HTTP 5xx rate above 5% for 5 minutes | Critical |
| High API latency | P95 latency above 2 seconds for 5 minutes | Warning |
| API pod restarts | More than 3 restarts within 10 minutes | Warning |
| Pod unavailable | Required API replicas unavailable | Critical |
| Database connection saturation | Connection utilization above 85% | Warning |
| High CPU utilization | CPU above 85% for 10 minutes | Warning |
| High memory utilization | Memory above 90% for 5 minutes | Critical |
| Redis unavailable | Health check fails repeatedly | Critical |

Alert thresholds must be reviewed and adjusted according to actual workload characteristics.

## 7. Troubleshooting High API Error Rates

### Symptoms

- HTTP 5xx responses increase.
- Users report intermittent application failures.
- API requests fail across multiple endpoints.

### Investigation Procedure

1. Open the API monitoring dashboard in Grafana.
2. Inspect HTTP request and error rates.
3. Identify affected API endpoints.
4. Check API pod readiness and restart counts.
5. Search Elasticsearch for corresponding application errors.
6. Inspect NGINX Ingress controller logs.
7. Verify PostgreSQL and Redis availability.
8. Compare the incident timeline with recent deployments.

### Possible Causes

- Application exceptions.
- Unhealthy API pods.
- Ingress routing problems.
- Database connectivity failures.
- Infrastructure resource exhaustion.

Refer to `API-001 — API Error Handling and Troubleshooting Guide`.

## 8. Troubleshooting High API Latency

### Symptoms

- API responses take longer than usual.
- P95 or P99 latency increases.
- Requests occasionally time out.

### Investigation Procedure

1. Inspect API latency dashboards.
2. Identify affected endpoints.
3. Compare latency across different services.
4. Check CPU and memory utilization.
5. Inspect PostgreSQL query performance.
6. Review connection pool utilization.
7. Inspect application logs for timeout errors.
8. Check whether a deployment or traffic spike occurred.

### Possible Causes

- Slow database queries.
- Connection pool exhaustion.
- Increased application processing time.
- Resource contention.
- External service delays.

Refer to `DB-001 — PostgreSQL Operations Guide`.

## 9. Troubleshooting Kubernetes Pod Restarts

### Symptoms

- Pod restart count increases.
- Application availability becomes unstable.
- Requests fail intermittently.

### Investigation Procedure

1. Identify the affected Kubernetes workload.
2. Inspect pod status and restart count.
3. Review pod events.
4. Inspect container termination reasons.
5. Check whether the pod was OOMKilled.
6. Review application startup logs.
7. Inspect CPU and memory resource limits.
8. Check recent deployment changes.

### Possible Causes

- Application crashes.
- Failed liveness probes.
- Memory exhaustion.
- Invalid configuration.
- Container startup failures.

Do not increase resource limits without checking actual resource consumption and workload requirements.

## 10. Log Investigation

When investigating a production incident, use the following information to narrow log searches:

- Service name.
- Pod name.
- Error message.
- Request correlation ID.
- Approximate incident timestamp.
- Log severity.
- Affected API endpoint.

Prioritize logs from the period immediately before and during the incident.

Correlate application logs with infrastructure metrics and deployment history.

Never include passwords, access tokens or other secrets in searchable log fields.

## 11. Incident Correlation

A single symptom can have multiple underlying causes.

For example, increased HTTP 503 responses may be associated with:

- Failed API readiness probes.
- Missing Kubernetes endpoints.
- Ingress controller problems.
- Application startup failures.

If database connections are exhausted, application requests may also become slow or fail.

Engineers should correlate:

1. HTTP error rate.
2. API pod readiness.
3. PostgreSQL connection utilization.
4. Application error logs.
5. Deployment timeline.

Do not conclude root cause based on one metric alone.

## 12. Incident Severity and Escalation

| Severity | Description | Response |
|---|---|---|
| Critical | Production service unavailable or major customer impact | Immediate escalation |
| High | Significant degradation affecting important functionality | Urgent investigation |
| Medium | Limited functionality or intermittent failures | Standard incident handling |
| Low | Minor issue without significant service impact | Track and resolve through normal operations |

Escalation responsibilities:

| Issue | Team |
|---|---|
| API application errors | Backend Engineering |
| Kubernetes and ingress failures | Platform Engineering |
| Database performance | Database Engineering |
| Authentication failures | Identity and Security |
| Infrastructure capacity | Cloud Operations |

## 13. Monitoring Best Practices

- Establish normal operating baselines.
- Monitor trends instead of relying only on individual measurements.
- Correlate metrics with logs.
- Review alert noise and false positives.
- Maintain dashboards for critical services.
- Verify monitoring coverage after infrastructure changes.
- Document significant incidents and their root causes.

## 14. Related Documentation

- `NEX-ARCH-001` — System Architecture
- `DEPLOY-001` — Production Deployment Runbook
- `DB-001` — PostgreSQL Operations Guide
- `API-001` — API Error Handling and Troubleshooting Guide
- `AUTH-001` — Authentication and JWT Troubleshooting
- `INC-001` — Production Incident: API 503 Errors

## 15. Ownership and Maintenance

The Platform Engineering Team owns this document.

Review monitoring rules, alert thresholds and dashboards whenever application architecture or operational requirements change.
