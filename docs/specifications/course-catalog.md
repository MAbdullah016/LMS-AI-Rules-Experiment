# Product specifications (natural language)

**Feature:** Course catalog (backend module: `courses`)  
**Product:** Pearson Skilling Suite / Skills Share Hub  
**When to use:** Agree scope, then `/run-requirements` on drafts **C-01** / **A-01**; implement via task loop. Ingested Phase 0 (see `docs/screens/INDEX.md`, `docs/product/spec-map.md`).

**References:** [SSH Pearson catalog](https://skillsharehub.com/pearson-vue/courses/), `LearnerCourseEnrollment` field names in My Courses (title, vendor, VUE, passing grade label) for consistency only — catalog is not enrollments.

**Architecture references (implementation):** `apps/backend/MODULE_ARCHITECTURE.md`, **`users/` module as the primary template** (`domain` → `infrastructure` → `operations` / `views`).

---

## Course catalog

**Name:** Course catalog  
**Who:** **Guest** (read published courses); **Administrator** (manage all courses)

**Goal:**  
Visitors see which certification tracks are offered before they apply. Administrators maintain the list: what appears on the website, exam identifiers, and visibility (draft / live / retired).

**Flow:**

1. Guest opens the catalog and sees **published** courses only.
2. Guest may open a single course for more detail (title, vendor, description, exam id, passing rule text).
3. Guest chooses **Apply** on a course — that selection is passed to the application flow **later** (not part of this feature); this feature only exposes **which courses exist** and their ids.
4. Administrator creates a new course (usually **draft**), edits content, then **publishes** or **archives** it.

**Data (each course):**

- **Title** — primary name (e.g. Microsoft Azure Administrator (AZ-104)).
- **Vendor name** — e.g. Microsoft, AWS, Cisco, ISC2, EC-Council.
- **VUE / exam number** — optional; empty when not applicable.
- **Passing grade label** — short text (e.g. grade required for certificate).
- **Description** — optional marketing or syllabus summary.
- **Status** — draft, published, or archived.
- **Sort order** — controls list order on the catalog.
- **Slug** — optional; for readable URLs if the frontend uses it.

**Rules:**

- Public access may **list and read** only **published** courses.
- **Draft** and **archived** courses are hidden from the public catalog.
- **Administrator** may create, update, publish, and **archive** courses.
- **Guest** and **learner** do not create or edit catalog entries.
- Courses are **never hard-deleted** in the product API — retirement is **archive only** (same idea as **user deactivate** in `users`, not row removal). Preserves referential integrity for future `course_id` on applications.
- Catalog does **not** enroll anyone and does **not** create user accounts.

**Administrator responsibilities:**

- Add/update Pearson and vendor tracks aligned with institute offerings.
- Publish when ready for the website; archive when retired.
- Keep VUE and passing-rule text accurate for cards and detail pages.

**Out of scope (this feature):**

- Application submit, pending status, admin approve/reject.
- Applicant `course_id` foreign key and register API (separate spec / task).
- Learner **enrollments** and **My Courses** (assigned rows per user).
- Pricing tiers (Study Only, Bundle), exam vouchers, license inventory.
- Instructor editing course content inside Pearson.
- WordPress sync — manual or future integration.

**Backend intent (`courses` app):**

- **Clean architecture:** business rules live in **`domain`** (`CourseEntity`, use cases). No Django/DRF imports in `domain/`. Framework code stays in `models/`, `operations/`, `views/`, `serializers/` so a future framework swap can keep domain + repository interfaces unchanged.
- **Shape:** match **`users`** — `CourseDataInterface`, `CourseRepository` (ABC), `CourseBoundaries`, memory + Django repositories, `CourseOperations` as the only ORM touchpoint.
- **Use cases (no hard delete):**
  - `CreateCourseUseCase`
  - `GetCourseUseCase` (admin detail, published detail, published paginated list, admin paginated list)
  - `PutCourseUseCase` (includes publish: status → published)
  - **`ArchiveCourseUseCase`** — sets status to **archived**; **no** `DeleteCourseUseCase` and **no** destroy-row API for operators
- **HTTP:** public `GET` published only; admin `POST` / `PUT` / **archive** action (dedicated route or `PUT` with archived status only via archive use case — implementer chooses one pattern, but must go through `ArchiveCourseUseCase`).
- **Permissions:** anonymous read published; administrator write/archive.
- **Tests:** unit tests through `ConfigurationRepository` + memory repo — entity validation, published list excludes draft/archived, archive idempotency / not-found rules, same style as `users` tests.
- **Clean code:** small use cases, validation on entity setters + use case guards, explicit error list (`CourseErrorList`), no business rules buried in views or serializers.

**Open questions:**

- Required vs optional **slug**; catalog URLs use id or slug.
- Filter catalog by **vendor** on public API for MVP or client-only.
- **Track / pathway** (Foundational, Expert) as a field now or only `sort_order` + vendor for MVP.
- Sample seed data: mirror a subset of [pearson-vue/courses](https://skillsharehub.com/pearson-vue/courses/) for dev.

---

_Add application link (`course_id` on register) and admin-portal UI in a later specification._