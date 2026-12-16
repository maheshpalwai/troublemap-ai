
# Operational Troubleshooting and Escalation SOP

**Document ID:** SOP-001  
**Category:** Operations  
**Version:** 1.0  
**Owner:** Site Reliability Engineering (SRE) Team  
**Applies To:** Production, staging, and development environments  
**Last Updated:** 2026-11-20  
**Status:** Active (Simulated Company Documentation)

---

## 1. Purpose

This SOP defines a consistent process for investigating, troubleshooting, resolving, and escalating technical incidents at Nexora Cloud.

The objective is to resolve issues using verified evidence, approved operational procedures, and documented technical knowledge.

Employees must avoid making assumptions based on symptoms alone.

## 2. Incident Classification

Classify an issue based on its impact.

| Severity | Description | Example |
|---|---|---|
| SEV-1 | Critical production outage affecting most users or core services | Entire API unavailable |
| SEV-2 | Major degradation affecting important functionality or many users | Persistent API 503 errors |
| SEV-3 | Limited impact affecting a specific feature or group | Intermittent authentication failures |
| SEV-4 | Minor issue with a workaround available | Non-critical dashboard display issue |

Severity may change as additional evidence becomes available.

## 3. Standard Troubleshooting Workflow

Every investigation should follow these stages.

### Step 1: Understand the Problem

Collect the following information:

- What exactly is failing?
- Which service, API, or feature is affected?
- When did the issue begin?
- Is the problem continuous or intermittent?
- Which users or environments are affected?
- What error message or HTTP status is observed?
- Is there a recent deployment or configuration change?

Do not assume that the component reporting an error is necessarily the root cause.

### Step 2: Determine the Scope

Identify whether the issue affects:

- One user or multiple users.
- One API endpoint or multiple endpoints.
- One application instance or all instances.
- One environment or multiple environments.
- One dependency or the overall application.

Compare affected and unaffected components to narrow the investigation.

### Step 3: Collect Evidence

Use the available observability tools.

**Metrics — Prometheus and Grafana**
- Request error rate.
- API latency.
- CPU and memory utilization.
- Pod restarts.
- Database connection utilization.
- Service availability.

**Logs — Fluent Bit and Elasticsearch**
- Application exceptions.
- Startup failures.
- Database connection errors.
- Authentication failures.
- Request correlation IDs.

**Kubernetes**
- Pod status and readiness.
- Container restart information.
- Deployment rollout status.
- Service endpoint availability.
- Recent events.

**Recent Changes**
- Application deployments.
- Database migrations.
- Configuration changes.
- Infrastructure changes.
- Authentication key rotation.

Refer to MON-001 for monitoring and observability procedures.

### Step 4: Form and Validate Hypotheses

Create possible explanations based on collected evidence.

For every hypothesis:

1. Identify the supporting evidence.
2. Identify evidence that contradicts it.
3. Determine what additional check can validate it.
4. Record the result.
5. Eliminate unsupported explanations.

Example:

**Symptom:** API returns HTTP 503 after deployment.

| Hypothesis | Evidence to Check |
|---|---|
| Application pods are not ready | Pod readiness status and readiness probe events |
| Ingress has no healthy endpoints | Kubernetes service endpoints |
| Application startup failed | Container logs and restart history |
| Database is unavailable | Database health and connection errors |
| Connection pool is exhausted | Active connections and pool utilization |

A hypothesis must not be treated as a confirmed root cause until supporting evidence is available.

Refer to DEPLOY-001, API-001, DB-001, and INC-001 when investigating API availability issues.

### Step 5: Apply an Approved Resolution

Before making changes:

- Identify the documented remediation procedure.
- Confirm the affected environment.
- Check whether the action requires approval.
- Understand possible service impact.
- Record the action and its expected outcome.

The following actions require authorization from the responsible service owner or an approved operational procedure:

- Restarting production workloads.
- Rolling back production deployments.
- Changing database configuration.
- Modifying production infrastructure.
- Rotating authentication credentials or signing keys.
- Scaling production services.

Never execute an undocumented destructive action simply because it appears likely to fix the issue.

### Step 6: Verify Recovery

After applying a resolution, verify:

- The original error is no longer occurring.
- Relevant API endpoints respond successfully.
- Application pods are healthy and ready.
- Dependency connections are functioning.
- Error rates and latency return to acceptable levels.
- No new failures have been introduced.

Monitor the affected service for an appropriate period.

A successful restart or deployment does not, by itself, prove that the underlying issue is resolved.

### Step 7: Document the Outcome

Record:

- Original problem.
- Affected services and users.
- Incident severity.
- Investigation timeline.
- Evidence collected.
- Confirmed root cause, if known.
- Actions performed.
- Recovery verification.
- Remaining risks and follow-up tasks.

For significant incidents, create a post-incident report with corrective and preventive actions.

## 4. Escalation Rules

Escalate an issue when:

- A production service outage is suspected.
- The issue continues despite documented troubleshooting.
- The root cause cannot be established.
- A database or infrastructure change is required.
- A security or authentication incident is suspected.
- The issue affects multiple services or teams.
- The available documentation does not provide a safe resolution.

| Issue Area | Responsible Team | Reference |
|---|---|---|
| Application and API | Backend Engineering | API-001 |
| Deployment and Kubernetes | DevOps / SRE | DEPLOY-001 |
| Database | Database Operations | DB-001 |
| Authentication | Security / Identity Team | AUTH-001 |
| Monitoring and observability | SRE | MON-001 |
| Cross-service incidents | Incident Management / SRE | SOP-001 |

## 5. Incident Handoff Requirements

When escalating, provide:

| Field | Required Information |
|---|---|
| Incident ID | Unique incident identifier, if available |
| Severity | SEV-1 to SEV-4 |
| Environment | Production, staging, or development |
| Affected Service | Service or endpoint name |
| Start Time | Approximate incident start time and timezone |
| Symptoms | Observed errors and user impact |
| Recent Changes | Deployments or configuration changes |
| Evidence | Relevant logs, metrics, and events |
| Actions Taken | Troubleshooting steps already performed |
| Current Status | Active, mitigated, or resolved |
| Assistance Needed | Specific support required |

Include correlation IDs and relevant log references when available. Do not include passwords, access tokens, or other secrets.

## 6. Evidence and Documentation Standards

Troubleshooting conclusions must distinguish between:

- **Observed fact:** Directly supported by logs, metrics, system state, or documented records.
- **Hypothesis:** A possible explanation that has not been confirmed.
- **Confirmed root cause:** An explanation supported by sufficient investigation evidence.
- **Unknown:** Information that cannot currently be established.

When multiple documents provide relevant information, compare them rather than relying on one isolated source.

If documentation is missing, outdated, or contradictory, report the limitation and escalate instead of inventing a procedure.

## 7. Related Documents

- NEX-ARCH-001 — System Architecture
- DEPLOY-001 — Production Deployment Runbook
- DB-001 — PostgreSQL Operations Guide
- API-001 — API Error Troubleshooting Guide
- AUTH-001 — Authentication and JWT Troubleshooting
- MON-001 — Monitoring and Alerting Guide
- INC-001 — API 503 Incident Postmortem

---

**End of Document**
