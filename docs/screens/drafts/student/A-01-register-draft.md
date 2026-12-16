# A-01 — Apply Register (draft)

> **Retrospective reconstruction** — not an approved functional spec.  
> Full traceability and evidence tags: [docs/product/A-01-functional-reconstruction.md](../../../product/A-01-functional-reconstruction.md).

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-01 |
| **Name** | Apply — Register |
| **Role** | student |
| **Type** | screen |
| **Route** | `/apply/register` (product entry **`/`** per R-A01-01; wildcard `**` → Register is observed implementation only) |
| **Build order** | 1 — apply flow entry; no account required to open form |
| **Functional source** | Reconstruction from tasks + walkthrough + code (original spec unavailable) |

## Context

See reconstruction doc § Spoken checklist (Phase 0). Summary: design **None**; local dev reference; mock **:3000** + portal **:4200**; related **WALKTHROUGH** + **A01-tasks**; extends built Register.

## User goal

- Start an application without an existing account.
- Submit identity and programme-interest fields once validation passes.
- After success, continue to **Eligibility** with **Registered** application status (R-A01-08). Client JWT storage is an **observed implementation** detail — see reconstruction cross-cutting.
- Optionally go to Sign in instead.

## Layout

```
+--------------------------------------------------+
| Portal header (Applicant)                         |
+----------+---------------------------------------+
| Stepper  |  Apply for the programme               |
| + status |  [form grid: inputs + radio groups]   |
|          |  [Submit application]  Sign in link     |
+----------+---------------------------------------+
```

## States

Happy path: **Browsing** → **AwaitingServer** → **Succeeded** (off-screen Eligibility).  
Edges: **ClientValidationFailed**, **ServerFieldErrors**, **FormError**.

**FormError** for network / unmapped server errors: **probe-only** coverage (QA-14, QA-15) — not saved in `A01-register.spec.ts`. See reconstruction § Verification coverage.

## Legacy behaviour

Numbered table in [A-01-functional-reconstruction.md](../../../product/A-01-functional-reconstruction.md) § Legacy behaviour.

## Open questions

Non-blocking: hidden back → sign-in; wildcard `**` redirect intent.  
Blocking for production cutover: mock vs Django registration parity (see reconstruction).  
QA-14/15: documented as probe-only (not an open product decision).

## API sketch

`POST register/applicant` (public); legacy `POST applicants` alias. Mock only for A-01 scope. JWT on success — observed handler behaviour, not R-A01-08 functional text.

## Deps

None — first screen in apply flow. Downstream: Eligibility (A-02+ not ingested here).