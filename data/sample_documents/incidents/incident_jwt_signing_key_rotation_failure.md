
# Incident Postmortem: JWT Signing Key Rotation Failure

**Document ID:** INC-003  
**Incident ID:** INC-2026-028  
**Category:** Authentication and Security Incident  
**Severity:** SEV-2  
**Environment:** Production  
**Incident Date:** 2026-11-27  
**Owner:** Security and Backend Engineering  
**Status:** Resolved (Simulated Company Incident)

---

## 1. Incident Summary

Nexora Cloud experienced widespread authentication failures following a JWT signing key rotation.

The authentication service began issuing tokens signed with a new signing key. However, some API instances continued validating tokens using an outdated verification key.

As a result, valid newly issued tokens were rejected by affected API instances.

## 2. Customer Impact

- Some users could not access authenticated API endpoints.
- Requests containing newly issued tokens received HTTP 401 responses.
- Authentication failures occurred intermittently depending on which API instance handled the request.
- Public endpoints that did not require authentication remained available.

No evidence indicated unauthorized access or exposure of signing keys.

## 3. Symptoms Observed

The engineering team observed:

- Increased HTTP 401 responses.
- Authentication logs containing JWT signature validation failures.
- Newly issued tokens failing validation on some API instances.
- Different validation behavior across application instances.
- Successful authentication on instances with the updated verification key.

The initial investigation considered token expiration and malformed client tokens.

## 4. Timeline

All timestamps are illustrative UTC records.

| Time | Event |
|---|---|
| 14:00 | Signing key rotation initiated |
| 14:05 | Authentication service began issuing tokens with the new key |
| 14:09 | Increased HTTP 401 responses observed |
| 14:15 | Security monitoring alert triggered |
| 14:22 | Backend team identified signature validation failures |
| 14:30 | Inconsistent verification key versions found across API instances |
| 14:42 | Configuration synchronization completed |
| 14:50 | Authentication success rates began recovering |
| 15:05 | New and existing valid tokens were verified across API instances |

## 5. Root Cause

The primary cause was inconsistent JWT verification key configuration across API instances during key rotation.

The authentication service issued JWTs using the new signing key, but some API instances continued using the previous verification key.

Those instances could not validate the signatures of newly issued tokens.

The failure occurred because signing and verification key configurations were not synchronized across all relevant application instances before the new key became active.

## 6. Contributing Factors

- Key rotation coordination was incomplete.
- Verification key distribution was not fully synchronized.
- Instance-level configuration visibility was insufficient.
- Authentication validation failures were not immediately correlated with the key rotation event.
- The rotation procedure lacked a complete cross-instance verification step.

## 7. Resolution

The security and backend teams:

1. Confirmed that newly issued tokens had valid signatures under the new key.
2. Identified API instances using outdated verification configuration.
3. Synchronized the verification key configuration.
4. Verified configuration consistency across API instances.
5. Tested token validation using newly issued tokens.
6. Monitored HTTP 401 rates and authentication success rates.
7. Confirmed normal authentication behavior.

The resolution was a controlled configuration synchronization. Signing keys were not exposed.

## 8. Corrective and Preventive Actions

| Action | Purpose |
|---|---|
| Introduce coordinated key rotation procedures | Prevent signing and verification mismatch |
| Validate key configuration across instances | Detect inconsistent deployments |
| Add key-version visibility to operational monitoring | Improve investigation |
| Alert on unusual JWT signature failures | Detect rotation-related failures |
| Document key overlap and transition procedures | Reduce authentication disruption |
| Add cross-instance authentication tests | Verify consistent token validation |

## 9. Important Technical Findings

JWT signing and verification are separate operations.

- The authentication service signs tokens using a private signing key.
- API instances verify signatures using the corresponding public verification key when asymmetric signing is used.
- Verification configuration must be compatible with the key used to sign the token.

A JWT signature validation failure does not automatically mean the token has expired.

HTTP 401 generally indicates an authentication problem, while HTTP 403 indicates that authentication succeeded but access is not authorized.

Decoding a JWT does not validate its signature.

During a planned key rotation, the system must coordinate key distribution and verification behavior so that valid tokens remain verifiable during the transition.

## 10. Lessons Learned

- Key rotation is a distributed configuration change.
- All relevant API instances must have compatible verification configuration.
- Signature failures should be investigated separately from token expiration.
- Authentication incidents should be correlated with recent security configuration changes.
- Key rotation procedures must include validation before and after activation.
- Signing keys and access tokens must never be included in incident reports or application logs.

## 11. Related Documents

- NEX-ARCH-001 — System Architecture
- AUTH-001 — Authentication and JWT Troubleshooting
- API-001 — API Error Troubleshooting Guide
- MON-001 — Monitoring and Alerting Guide
- DEPLOY-001 — Production Deployment Runbook
- SOP-001 — Operational Troubleshooting and Escalation SOP

---

**End of Document**
