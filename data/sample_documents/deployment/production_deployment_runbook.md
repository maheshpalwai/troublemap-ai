
# Nexora Cloud — Production Deployment Runbook

**Document ID:** DEPLOY-001  
**Category:** Deployment  
**Version:** 1.0  
**Owner:** Platform Engineering Team  
**Last Updated:** 2026-11-22  
**Status:** Active  
**Classification:** Internal Technical Documentation

---

## 1. Purpose

This runbook describes the standard procedure for deploying new application versions to the Nexora Cloud production environment.

It covers deployment prerequisites, execution, post-deployment validation, failure handling and rollback procedures.

This runbook applies to the FastAPI backend, React frontend and background worker services.

For the overall infrastructure architecture, refer to `NEX-ARCH-001 — System Architecture`.

## 2. Deployment Overview

Nexora Cloud uses GitHub Actions, Docker, Amazon ECR and Kubernetes for application deployment.

The deployment process follows these stages:

1. Code approval and merge.
2. Automated test execution.
3. Docker image creation.
4. Image publishing to Amazon ECR.
5. Kubernetes deployment update.
6. Rolling deployment.
7. Post-deployment validation.

Production deployments must be approved by the Platform Engineering Team.

## 3. Deployment Prerequisites

Before initiating a production deployment, verify the following:

- Changes have been merged into the main branch.
- Required automated tests have passed.
- Docker images have been built successfully.
- The new image is available in Amazon ECR.
- Required environment variables and configuration changes are reviewed.
- Database migration compatibility has been verified.
- The deployment window has been approved.
- The previous stable image version is available for rollback.

Do not proceed when critical automated tests are failing.

## 4. Deployment Procedure

### Step 1: Verify the Release

Confirm that the release version and commit identifier match the approved release.

Check the GitHub Actions workflow status.

Expected result:

- Build successful.
- Automated tests successful.
- Docker image published.
- No critical pipeline errors.

### Step 2: Verify the Container Image

Confirm that the required image exists in Amazon ECR.

The image tag must correspond to the approved release version.

Avoid using the `latest` tag for production deployments because it does not provide reliable release identification.

### Step 3: Update Kubernetes Deployment

Update the image reference in the Kubernetes deployment configuration.

The following application workloads may require updates:

- `api-deployment`
- `frontend-deployment`
- `worker-deployment`

Apply the approved deployment configuration through the deployment pipeline.

### Step 4: Monitor the Rolling Update

Kubernetes gradually replaces existing pods with new pods.

During the rollout, verify:

- New pods are scheduled successfully.
- Container images are pulled successfully.
- Readiness probes pass.
- No unexpected pod restarts occur.
- Application logs do not show critical startup errors.

### Step 5: Validate Application Health

After deployment, verify:

- `/health` returns HTTP 200.
- `/ready` indicates readiness.
- API endpoints respond successfully.
- Authentication works.
- Database connectivity is functional.
- Background workers process jobs successfully.

A successful health endpoint alone is not sufficient to confirm the entire system is operational.

## 5. Post-Deployment Monitoring

For at least 15 minutes after deployment, the Platform Engineering Team must monitor:

| Metric | What to Check |
|---|---|
| HTTP 5xx rate | Unexpected increase in server errors |
| API latency | Significant increase in response time |
| Pod restarts | Unexpected container restarts |
| CPU utilization | Resource saturation |
| Memory utilization | Memory pressure or OOM events |
| Database connections | Connection pool saturation |
| Background jobs | Processing failures or growing queue |

Use Grafana dashboards and Elasticsearch logs for investigation.

## 6. Deployment Failure Handling

### Scenario A: API Returns HTTP 503

Possible causes:

- New API pods are not ready.
- Readiness probes are failing.
- Ingress cannot reach healthy backend endpoints.
- Application startup failed.
- An upstream dependency is unavailable.

Investigation procedure:

1. Check Kubernetes pod status.
2. Inspect pod readiness and restart counts.
3. Review API container logs.
4. Inspect NGINX Ingress controller logs.
5. Verify PostgreSQL and Redis availability.
6. Check whether the issue began immediately after deployment.

Do not assume that every HTTP 503 error is caused by an application deployment.

### Scenario B: Container Fails to Start

Possible causes:

- Invalid environment configuration.
- Missing application dependencies.
- Incorrect container image.
- Application startup exception.
- Resource constraints.

Investigation procedure:

1. Inspect pod events.
2. Review container startup logs.
3. Verify image availability.
4. Check environment configuration.
5. Inspect resource limits and utilization.

### Scenario C: Database Migration Failure

Possible causes:

- Invalid migration.
- Schema incompatibility.
- Database permission issues.
- Existing data violating migration constraints.

Stop the rollout and escalate to the database owner.

Do not manually modify production database schemas without an approved recovery procedure.

## 7. Rollback Procedure

A rollback should be considered when a deployment causes a critical regression that cannot be safely resolved within the approved incident response window.

Before rollback:

- Confirm the last known stable release.
- Review database migration compatibility.
- Obtain approval from the authorized release owner.
- Identify whether the problem affects only the new application version or shared infrastructure.

Rollback steps:

1. Stop further deployment progression.
2. Identify the last known stable image version.
3. Restore the previous image reference.
4. Apply the approved rollback deployment.
5. Monitor Kubernetes rollout status.
6. Validate application health and critical API operations.
7. Confirm recovery using monitoring dashboards.

Important:

Application rollback does not automatically reverse database schema migrations.

If a migration is incompatible with the previous application version, follow the approved database recovery procedure.

## 8. Escalation

Escalate deployment failures under the following conditions:

| Condition | Escalation Team |
|---|---|
| API unavailable | Platform Engineering |
| Database migration failure | Database Engineering |
| Authentication failure | Identity and Security |
| Infrastructure resource exhaustion | Cloud Operations |
| CI/CD pipeline failure | DevOps Engineering |

Provide the following information during escalation:

- Release version
- Deployment timestamp
- Affected service
- Error messages
- Relevant logs
- Monitoring observations
- Troubleshooting steps already performed

## 9. Deployment Completion Criteria

A deployment is considered successful when:

- All required pods are healthy.
- Readiness probes pass.
- Critical API operations succeed.
- Authentication is functional.
- Database connectivity is confirmed.
- No critical increase in error rates is observed.
- Background workers operate normally.
- Monitoring remains stable during the observation period.

## 10. Related Documentation

- `NEX-ARCH-001` — System Architecture
- `DB-001` — PostgreSQL Operations Guide
- `API-001` — API Error Handling and Troubleshooting
- `MON-001` — Monitoring and Alerting Guide
- `INC-001` — Production Incident: API 503 Errors

## 11. Ownership and Maintenance

The Platform Engineering Team owns this runbook.

The document must be reviewed whenever deployment procedures, Kubernetes configurations or release management policies change.
