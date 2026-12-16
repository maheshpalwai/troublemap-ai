
# Background Worker and Queue Processing Guide

**Document ID:** WORKER-001  
**Category:** Infrastructure and Application Operations  
**Version:** 1.0  
**Owner:** Platform Engineering Team  
**Last Updated:** 2026-11-22  
**Status:** Active (Simulated Company Documentation)

---

## 1. Purpose

This document explains how Nexora Cloud processes asynchronous background jobs and how engineers should investigate queue and worker-related problems.

Background processing allows the API to accept requests without waiting for time-consuming operations to finish.

Typical workloads include:

- Sending notification emails.
- Generating reports.
- Processing uploaded files.
- Running scheduled maintenance tasks.
- Performing non-critical data synchronization.

## 2. Architecture Overview

Nexora Cloud uses Python 3.11, FastAPI, Redis 7, PostgreSQL 16, and Kubernetes.

The background processing architecture contains:

| Component | Responsibility |
|---|---|
| FastAPI | Accepts requests and creates background jobs |
| Redis | Provides queue infrastructure |
| Worker Deployment | Executes asynchronous jobs |
| PostgreSQL | Stores application data and relevant job records |
| Prometheus | Collects operational metrics |
| Grafana | Displays monitoring dashboards |

Redis is used as the queue transport. PostgreSQL remains the persistent application data store.

The exact job-state persistence implementation depends on the individual application workflow.

## 3. Background Job Lifecycle

A typical asynchronous job follows this lifecycle:

1. A client sends a request to the API.
2. The API validates the request.
3. The application creates a background job.
4. The job is submitted to the Redis-backed queue.
5. An available worker retrieves the job.
6. The worker executes the required operation.
7. The result or execution status is recorded according to the application workflow.
8. The job is marked completed or failed.

The API may return an acknowledgment before the background operation finishes.

An accepted request does not guarantee successful job completion.

## 4. Worker Deployment

Background workers run as Kubernetes workloads.

The worker deployment is named:

`worker-deployment`

Engineers should inspect:

- Desired and available replicas.
- Pod readiness.
- Container restart counts.
- Resource utilization.
- Application startup logs.
- Worker execution logs.

Worker availability and queue health must be evaluated separately.

A healthy worker pod does not necessarily mean that jobs are being processed successfully.

## 5. Common Problems

### 5.1 Jobs Remain Pending

**Symptoms:**
- Jobs accumulate in the queue.
- Processing time increases.
- Users experience delayed results.
- Queue depth remains elevated.

**Possible explanations:**
- No available workers.
- Worker deployment has insufficient replicas.
- Workers are unable to connect to Redis.
- Workers are busy processing long-running jobs.
- Job execution is blocked by a downstream dependency.

**Investigation:**
1. Check queue depth and oldest-job age.
2. Inspect worker pod readiness.
3. Review worker logs.
4. Verify Redis connectivity.
5. Check PostgreSQL and other required dependencies.
6. Compare incoming job volume with processing throughput.

Do not conclude that Redis is unavailable merely because jobs are pending.

### 5.2 Jobs Fail Repeatedly

**Symptoms:**
- Multiple jobs fail.
- Similar error messages appear in worker logs.
- Failed jobs are retried.
- Processing throughput decreases.

**Possible explanations:**
- Invalid job input.
- Application exceptions.
- Database connection failures.
- Redis connection interruptions.
- External service timeouts.
- Incorrect application configuration.

**Investigation:**
1. Identify the affected job type.
2. Inspect the job's error details.
3. Compare successful and failed executions.
4. Check dependency health.
5. Identify whether failures began after a deployment.
6. Determine whether the issue affects one job type or all jobs.

Repeated failures should not be treated as a reason to retry indefinitely.

### 5.3 Worker Pods Restart Frequently

**Symptoms:**
- Worker restart count increases.
- Processing becomes inconsistent.
- Jobs remain pending.
- Container logs show startup or runtime errors.

**Investigation:**
- Inspect pod status and restart history.
- Review container logs.
- Check CPU and memory utilization.
- Inspect Kubernetes events.
- Review recent deployment changes.
- Check dependency connection errors.

Refer to NEX-ARCH-001 for workload architecture.

### 5.4 Queue Processing Is Slow

**Symptoms:**
- Queue depth grows.
- Job completion time increases.
- Worker utilization remains high.
- Users receive delayed results.

**Possible explanations:**
- Incoming workload exceeds processing capacity.
- Individual jobs take longer than expected.
- Workers are blocked by slow dependencies.
- Resource constraints affect execution.
- Worker replicas are insufficient.

**Investigation:**
Compare job arrival rate, completion rate, execution duration, worker utilization, and dependency latency.

Do not increase worker replicas without considering downstream database and service capacity.

### 5.5 Jobs Are Processed More Than Once

**Symptoms:**
- Duplicate notifications.
- Repeated report generation.
- Repeated updates to application records.
- Similar job executions appear multiple times.

**Possible explanations:**
- Retry after an uncertain execution outcome.
- Worker interruption before acknowledgment.
- Duplicate job submission.
- Missing application-level idempotency controls.

**Recommended practices:**
- Assign unique job identifiers.
- Make job handlers idempotent where possible.
- Track execution attempts.
- Avoid assuming that queue delivery guarantees exactly-once execution.
- Investigate duplicate submissions before deleting queue entries.

## 6. Retry and Failure Handling

Retries should be bounded and controlled.

Recommended practices:

- Define a maximum retry count.
- Use backoff between retry attempts.
- Distinguish transient errors from permanent failures.
- Record failure reasons.
- Prevent invalid jobs from retrying indefinitely.
- Provide a controlled process for reviewing and reprocessing failed jobs.

A permanent validation error should not be retried as though it were a temporary network interruption.

## 7. Monitoring and Observability

Use Prometheus and Grafana to monitor:

| Metric | Purpose |
|---|---|
| Queue depth | Measures pending workload |
| Oldest job age | Identifies delayed processing |
| Job completion rate | Measures worker throughput |
| Job failure rate | Detects execution problems |
| Job execution duration | Identifies slow workloads |
| Worker availability | Measures available processing capacity |
| Worker CPU and memory | Identifies resource pressure |
| Retry count | Identifies repeated failures |

Correlate worker metrics with Redis availability, PostgreSQL performance, API traffic, and recent deployments.

Refer to MON-001 for monitoring and alerting procedures.

## 8. Operational Safety

The following actions require authorization or an approved operational procedure:

- Restarting production worker deployments.
- Scaling worker replicas.
- Purging or flushing queues.
- Reprocessing failed production jobs.
- Modifying retry policies.
- Deleting job records.
- Changing Redis configuration.

Purging a queue can permanently remove pending work.

Before reprocessing a job, check whether the original operation may already have completed. Otherwise, duplicate side effects may occur.

## 9. Troubleshooting Decision Guide

| Observation | Investigation Direction |
|---|---|
| Jobs remain pending | Check worker availability, queue depth, and dependencies |
| Jobs fail repeatedly | Inspect job errors, retries, and application logs |
| Worker pods restart | Inspect container logs, resources, and Kubernetes events |
| Queue grows continuously | Compare incoming job rate with processing throughput |
| Duplicate operations occur | Inspect retries, duplicate submissions, and idempotency |
| Processing slows after deployment | Compare worker versions and recent configuration changes |

These observations indicate investigation directions, not confirmed root causes.

## 10. Related Documents

- NEX-ARCH-001 — System Architecture
- DEPLOY-001 — Production Deployment Runbook
- DB-001 — PostgreSQL Operations Guide
- REDIS-001 — Redis Cache Operations Guide
- MON-001 — Monitoring and Alerting Guide
- API-001 — API Error Troubleshooting Guide
- SOP-001 — Operational Troubleshooting and Escalation SOP

---

**End of Document**
