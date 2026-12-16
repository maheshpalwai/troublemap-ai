
# Nexora Cloud — Production Incident Postmortem: API 503 Errors

**Document ID:** INC-001  
**Category:** Incident Report  
**Incident ID:** INC-2026-014  
**Severity:** Critical  
**Affected Service:** FastAPI Backend  
**Owner:** Platform Engineering Team  
**Incident Date:** 2026-11-18  
**Report Date:** 2026-11-19  
**Status:** Resolved  
**Classification:** Internal Technical Documentation

---

## 1. Executive Summary

Nexora Cloud experienced a production availability incident in which API requests intermittently returned HTTP 503 Service Unavailable responses.

The incident occurred following a production deployment of the FastAPI backend.

Initial investigation indicated that the API pods were running, but the Kubernetes readiness probes were failing for newly deployed instances.

The investigation identified an application startup delay caused by database connection initialization. The readiness probe began checking the application before database initialization had completed.

As a result, newly deployed API pods were temporarily marked as not ready, reducing the number of healthy backend endpoints available to the NGINX Ingress Controller.

The issue was resolved after the Platform Engineering Team restored the previous stable application version and the Backend Engineering Team corrected the startup readiness configuration.

## 2. Customer Impact

During the incident:

- Some users experienced HTTP 503 responses.
- Certain API operations were temporarily unavailable.
- Existing application sessions were not directly invalidated.
- Requests requiring affected API instances failed intermittently.

The incident affected production API availability.

No evidence of unauthorized access or data loss was identified during the investigation.

## 3. Incident Symptoms

The initial reports included:

- HTTP 503 responses from multiple API endpoints.
- Intermittent failures immediately following deployment.
- Increased API error rate in Grafana.
- Kubernetes readiness probe failures.
- Newly deployed API pods remaining in a not-ready state.

The API containers were running, but running status alone did not indicate that the pods were ready to serve traffic.

## 4. Incident Timeline

The following times are illustrative incident records.

| Time (UTC) | Event |
|---|---|
| 09:00 | Production deployment initiated |
| 09:04 | New API pods started |
| 09:06 | Readiness probe failures observed |
| 09:08 | HTTP 503 error rate increased |
| 09:12 | Platform Engineering began investigation |
| 09:18 | Database initialization delay identified |
| 09:25 | Rollback approved |
| 09:32 | Previous stable version restored |
| 09:38 | API readiness checks passed |
| 09:45 | Error rate returned to normal |
| 10:00 | Incident marked resolved |

## 5. Initial Investigation

The Platform Engineering Team reviewed the following signals:

### 5.1 Grafana

The API dashboard showed:

- Increased HTTP 5xx responses.
- Reduced healthy API capacity.
- Readiness-related availability degradation.

### 5.2 Kubernetes

The API deployment showed:

- Newly created pods running.
- Readiness probes failing.
- A reduced number of ready endpoints.

### 5.3 Application Logs

The application logs showed that database connection initialization was taking longer than expected.

### 5.4 NGINX Ingress

The ingress controller logs indicated that healthy upstream backend availability had decreased.

The combined evidence suggested that the problem was related to API pod readiness rather than a complete Kubernetes cluster outage.

## 6. Root Cause

The root cause was a mismatch between application startup behavior and Kubernetes readiness probe timing.

The FastAPI application initialized its database connection during startup.

Following the deployment, database connection initialization took longer than the readiness probe's configured initial delay.

The readiness probe therefore failed before the application had completed its initialization.

Kubernetes continued to classify the affected pods as not ready.

The NGINX Ingress Controller could not route normal traffic to pods that were not registered as healthy endpoints.

This reduced available API capacity and resulted in HTTP 503 responses.

## 7. Contributing Factors

The investigation identified several contributing factors:

1. The readiness probe timing did not account for the application's startup initialization.
2. Database initialization duration was not sufficiently represented in deployment validation.
3. Deployment monitoring did not immediately identify the reduction in healthy API endpoints.
4. The release validation process focused more on container startup than application readiness.

PostgreSQL was available during the incident. The investigation did not identify database unavailability or connection pool exhaustion as the root cause.

## 8. Resolution

The Platform Engineering Team initiated an approved rollback to the previous stable API image.

After rollback:

- Previous API pods became ready.
- Healthy Kubernetes endpoints were restored.
- NGINX Ingress routing recovered.
- HTTP 503 responses decreased.
- API availability returned to normal.

The Backend Engineering Team subsequently corrected the readiness configuration and validated the startup process in staging.

## 9. Corrective Actions

| Action | Responsible Team | Priority |
|---|---|---|
| Review readiness probe initial delay | Backend Engineering | High |
| Validate database initialization during startup | Backend Engineering | High |
| Add readiness failure monitoring | Platform Engineering | High |
| Improve deployment health validation | Platform Engineering | Medium |
| Document startup dependencies | Backend Engineering | Medium |
| Review deployment rollback procedures | Platform Engineering | Medium |

## 10. Lessons Learned

### Running Does Not Mean Ready

A Kubernetes pod can be running while its application is not ready to serve requests.

### Readiness Probes Must Reflect Application Behavior

Probe configuration must account for legitimate application initialization time.

### Correlate Multiple Evidence Sources

The root cause became clear only after correlating:

- Grafana API error metrics.
- Kubernetes readiness probe failures.
- FastAPI startup logs.
- NGINX Ingress upstream availability.
- Deployment history.

### Avoid Premature Root Cause Conclusions

The presence of database initialization delays did not mean PostgreSQL itself was unavailable.

The failure occurred because application startup and readiness configuration were not properly aligned.

## 11. Prevention Measures

The following prevention measures were introduced:

- Review readiness probe configuration for application startup dependencies.
- Validate readiness behavior during staging deployments.
- Monitor the number of healthy API endpoints.
- Include application readiness in deployment success criteria.
- Correlate deployment events with HTTP error-rate alerts.

## 12. Related Documentation

- `NEX-ARCH-001` — System Architecture
- `DEPLOY-001` — Production Deployment Runbook
- `API-001` — API Error Handling and Troubleshooting Guide
- `DB-001` — PostgreSQL Operations Guide
- `MON-001` — Monitoring and Alerting Guide

## 13. Ownership and Maintenance

The Platform Engineering Team owns this postmortem.

The document should be retained as historical incident knowledge and referenced during future investigations involving API availability, Kubernetes readiness and deployment-related failures.
