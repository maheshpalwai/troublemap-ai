
# Nexora Cloud — Authentication and JWT Troubleshooting Guide

**Document ID:** AUTH-001  
**Category:** Authentication  
**Version:** 1.0  
**Owner:** Identity and Security Team  
**Last Updated:** 2026-11-26  
**Status:** Active  
**Classification:** Internal Technical Documentation

---

## 1. Purpose

This document describes the authentication architecture used by Nexora Cloud and provides troubleshooting procedures for OAuth 2.0, JSON Web Tokens (JWT), token validation and authorization failures.

It is intended for backend engineers, security engineers and technical support personnel.

For API-level error handling, refer to `API-001 — API Error Handling and Troubleshooting Guide`.

## 2. Authentication Architecture

Nexora Cloud uses OAuth 2.0-based authentication with JWT access tokens.

The Authentication Service is responsible for issuing and validating authentication credentials.

Protected API requests include an access token in the HTTP Authorization header.

The FastAPI application validates the token before allowing access to protected endpoints.

The authentication architecture includes:

- OAuth 2.0 authorization flow.
- JWT access tokens.
- Token signature verification.
- Token expiration validation.
- Issuer and audience validation.
- Role-based access control.

## 3. OAuth 2.0 Overview

OAuth 2.0 is an authorization framework that allows applications to obtain limited access to protected resources.

Nexora Cloud uses an approved OAuth 2.0 authorization flow for user authentication.

The general process is:

1. User initiates authentication.
2. The client redirects the user to the authorization service.
3. The user completes the authentication process.
4. The authorization service issues an authorization response.
5. The client obtains an access token through the configured flow.
6. The client sends the access token with protected API requests.
7. The API validates the token before processing the request.

The exact authorization flow and client configuration are maintained by the Identity and Security Team.

## 4. JSON Web Token Structure

A JWT consists of three parts:

1. Header
2. Payload
3. Signature

The parts are separated by periods.

### Header

Contains token metadata, including the signing algorithm and token type.

### Payload

Contains claims describing the token.

Common claims include:

| Claim | Purpose |
|---|---|
| `iss` | Token issuer |
| `sub` | Subject identifier |
| `aud` | Intended audience |
| `exp` | Expiration time |
| `iat` | Issued-at time |
| `nbf` | Not-before time |
| `jti` | Unique token identifier, when present |

### Signature

The signature allows the receiving service to verify that the token was issued by a trusted authority and has not been modified.

The API must use the approved signature verification configuration.

Decoding a JWT does not prove that it is valid.

## 5. Access Token Validation

Before processing a protected request, the API validates:

- Token presence.
- Token structure.
- Signature validity.
- Expiration time.
- Issuer.
- Audience.
- Not-before claim, when present.
- Required permissions or roles.

Requests that fail authentication or authorization checks must be rejected.

## 6. HTTP 401 — Authentication Failure

### Symptoms

- API returns HTTP 401.
- Users are repeatedly redirected to sign in.
- API clients cannot access protected endpoints.
- Previously working access tokens are rejected.

### Possible Causes

- Authorization header is missing.
- Access token has expired.
- Token signature is invalid.
- Token issuer is incorrect.
- Token audience does not match the API.
- Authentication service configuration has changed.
- Signing key rotation has not been handled correctly.

### Troubleshooting Procedure

1. Verify that the request includes the Authorization header.
2. Confirm that the expected Bearer token format is used.
3. Inspect token expiration metadata without exposing the token.
4. Verify the configured issuer.
5. Verify the expected audience.
6. Check signature verification configuration.
7. Inspect authentication service availability.
8. Review recent signing key or identity configuration changes.

Do not assume that every HTTP 401 response is caused by an expired token.

## 7. HTTP 403 — Forbidden

### Symptoms

- User authentication succeeds.
- API returns HTTP 403.
- Certain operations are inaccessible.
- Access differs between user roles.

### Possible Causes

- User lacks the required role.
- Required permission is missing.
- Resource-level authorization denies access.
- Role or permission configuration has changed.
- Access policy is incorrectly configured.

### Troubleshooting Procedure

1. Confirm that the user is authenticated.
2. Identify the protected resource or operation.
3. Check the user's assigned roles.
4. Verify the required permissions.
5. Review authorization policy configuration.
6. Check recent role or permission changes.
7. Escalate unexpected authorization behavior to the Identity and Security Team.

Authentication establishes identity; authorization determines what that identity is allowed to do.

## 8. Expired Access Tokens

JWT access tokens contain an expiration claim represented by `exp`.

When the current time exceeds the token expiration time, the API must reject the token.

Common symptoms:

- Requests begin failing after a period of successful usage.
- API clients receive HTTP 401.
- Users are redirected to authenticate again.

Troubleshooting:

1. Inspect the expiration metadata.
2. Check the client token refresh process.
3. Verify that the authorization service is available.
4. Review the client application's token lifecycle.
5. Check whether the system clocks are synchronized.

Do not extend token validity as an immediate workaround without security approval.

## 9. Invalid JWT Signature

### Symptoms

- Token validation fails.
- API returns HTTP 401.
- Authentication logs report signature verification errors.

### Possible Causes

- Token has been modified.
- Incorrect verification key.
- Signing key rotation.
- Unsupported signing algorithm.
- Incorrect key selection.

### Troubleshooting Procedure

1. Identify the configured signing algorithm.
2. Verify the trusted key configuration.
3. Check whether signing keys were recently rotated.
4. Verify that the API uses the correct public key or approved verification mechanism.
5. Review authentication service logs.

Never disable signature verification to resolve authentication failures.

## 10. Authentication Service Unavailability

### Symptoms

- New authentication requests fail.
- Token issuance is unavailable.
- Login operations return server errors.
- Authentication-dependent operations are disrupted.

### Possible Causes

- Authentication service pods are unavailable.
- Database connectivity failure.
- Incorrect service configuration.
- Kubernetes networking problems.
- Infrastructure resource exhaustion.

### Troubleshooting Procedure

1. Check authentication service pod status.
2. Inspect application logs.
3. Verify PostgreSQL connectivity.
4. Review Kubernetes service endpoints.
5. Inspect infrastructure monitoring dashboards.
6. Escalate to Platform Engineering and Identity and Security.

Refer to `DB-001 — PostgreSQL Operations Guide` for database connectivity diagnostics.

## 11. Security Guidelines

- Never log complete access tokens.
- Never share authentication secrets in incident reports.
- Do not disable token signature validation.
- Do not bypass authorization checks.
- Use approved secret storage mechanisms.
- Follow the organization's key rotation procedures.
- Escalate suspected token compromise immediately.

## 12. Escalation

| Condition | Escalation Team |
|---|---|
| Token issuance failure | Identity and Security |
| Invalid signature | Identity and Security |
| Expired token handling | Backend Engineering |
| Incorrect user permissions | Identity and Security |
| Authentication service unavailable | Platform Engineering |
| Database-related authentication failure | Database Engineering |

## 13. Related Documentation

- `NEX-ARCH-001` — System Architecture
- `API-001` — API Error Handling and Troubleshooting Guide
- `DB-001` — PostgreSQL Operations Guide
- `DEPLOY-001` — Production Deployment Runbook
- `MON-001` — Monitoring and Alerting Guide

## 14. Ownership and Maintenance

The Identity and Security Team owns this document.

Review it whenever OAuth configuration, JWT validation policies, signing keys or authorization procedures change.
