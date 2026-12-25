# LUMEN CAD — Google OAuth End-to-End Verification

**Record date:** 2026-12-25  
**Application:** https://lumen-cad-app-production.up.railway.app  
**Callback configured for production:** https://lumen-cad-app-production.up.railway.app/oauth2callback

## User-confirmed outcome

On 2026-12-25, the project owner reported that after signing in, Google returns them to the LUMEN CAD application and the application is working.

This is recorded as **OWNER-REPORTED: GOOGLE SIGN-IN ROUND TRIP SUCCESSFUL**.

## Verification classification

| Check | Evidence | Status |
|---|---|---|
| LUMEN CAD sign-in initiates Google flow | Owner report | Confirmed by owner |
| Google sign-in completes and returns to app | Owner report | Confirmed by owner |
| App is usable after return | Owner report | Confirmed by owner |
| Google Cloud OAuth client settings independently inspected | No direct Google Cloud inspection record | Not independently verified |
| OAuth credentials independently compared with Railway secrets | Secret values are not readable through current connected access | Not independently verified |
| Protected-route/session persistence and logout/re-login tested independently | No separate test record | Not independently verified |

## Result

The owner has confirmed the end-user sign-in journey reaches the working application. Record the operational user-facing result as successful, while retaining the distinction between owner-confirmed behavior and independent credential/configuration inspection.

No credentials were rotated and no production configuration was changed as part of this verification record.

## Follow-up evidence

If additional hardening is required, record separate tests for protected-route access, session persistence across refresh, logout, and a fresh sign-in. Do not request or store passwords, OAuth authorization codes, cookies, access tokens, refresh tokens, or client secrets in project documentation.
