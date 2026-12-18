# Terminology

| Term | Meaning |
|------|---------|
| **Portal** | Role-facing Angular app (`student-portal`, `admin-portal`, `instructor-portal`). |
| **Applicant** | User in the public apply flow before full learner account; header shows "Applicant". |
| **Learner** | Signed-in user completing orientation and courses. |
| **Envelope** | `{ status: 'success', data }` \| `{ status: 'error', code, message }` — pages never parse raw HTTP status. |
| **Handler** | Function in `shared/services/handlers` — sole API entry from pages. |
| **Test API** | `npm run mock-api` — Node server using `backend/*.json`; not shipped in Angular bundle. |
| **Django API** | `apps/backend` — REST modules, JWT auth, domain/use-case layout. |
| **Screen** | One routed UX unit; canonical spec in `docs/screens/{id}.md`. |
| **Task** | Build unit in `docs/tasks/{feature}.md` decomposed from a screen spec. |
| **Course catalog** | Published certification tracks offered for apply (guest/admin); Django `courses` module; not enrollments. Distinct from **My Courses**. |
| **My Courses** | Learner dashboard listing enrolled certification tracks; MVP FSD §4. |
| **Refine** | Learner UI control to filter courses by status and change sort order (FSD §4.2). |
| **VUE number** | Official exam identifier shown on a course card when applicable. |
| **Application (pending)** | Guest-submitted apply record awaiting administrator review; **application_status** **pending**, includes **course_id**. |
| **Application (approved / rejected)** | Administrator decision on a **pending** application; **approved** allows onboarding; **rejected** stores **rejection_reason** and does not create a user account. |