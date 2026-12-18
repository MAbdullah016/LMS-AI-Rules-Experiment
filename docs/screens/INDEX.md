# Screen inventory

Canonical specs: `docs/screens/{screen-id}.md` (after Phase 1). Drafts: `docs/screens/drafts/**`. Split parents keep inventory rows but are not designed or tasked — work on **pieces**.

## Rules

| Column | Meaning |
|--------|---------|
| **Id** | kebab-case filename without `.md` |
| **App** | Angular project |
| **Route** | Primary path |
| **Status** | `draft` \| `requirements` \| `decomposed` \| `shipping` \| `shipped` \| `split-parent` |
| **Doc** | Draft or canonical spec path |

## Build order

| Order | Id | Rationale |
|-------|-----|-----------|
| 1 | L-01-my-courses | First post-onboarding learner hub; links orientation/sign-in stubs to real destination |
| 2 | C-011-published-catalog-api | Public read + course persistence owner; mergeable without UI |
| 3 | A-011-courses-admin-api | Admin mutations on same `courses` module; after public read foundation |
| 4 | C-012-student-catalog-ui | Guest catalog routes consume published API |
| 5 | A-012-admin-catalog-ui | Admin portal after admin API |
| 6 | A-021-applicant-application-api | Guest **PENDING** apply + admin approve/reject; after **C-012** |

## Inventory

| Id | App | Route | Status | Doc |
|----|-----|-------|--------|-----|
| L-01-my-courses | student-portal | `/my-courses` | shipped | `docs/screens/student/L-01-my-courses.md` |
| C-01-course-catalog | student-portal | `/courses` | split-parent | `docs/screens/student/C-01-course-catalog.md` (pieces: C-011, C-012) |
| C-011-published-catalog-api | backend `courses` | N/A | shipped | `docs/screens/student/C-011-published-catalog-api.md` |
| C-012-student-catalog-ui | student-portal | `/courses` | shipped | `docs/screens/student/C-012-student-catalog-ui.md` |
| A-01-manage-courses | admin-portal | TBD | split-parent | `docs/screens/admin/A-01-manage-courses.md` (pieces: A-011, A-012) |
| A-011-courses-admin-api | backend `courses` | N/A | shipped | `docs/screens/admin/A-011-courses-admin-api.md` |
| A-012-admin-catalog-ui | admin-portal | TBD | requirements | `docs/screens/admin/A-012-admin-catalog-ui.md` |
| A-021-applicant-application-api | backend `applicants` | N/A | decomposed | `docs/screens/admin/A-021-applicant-application-api.md` |