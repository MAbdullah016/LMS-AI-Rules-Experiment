# Product specifications (natural language)

Simple requirements for **Pearson Skilling Suite**. No technical IDs or API detail here.

**When to use:** Write here first, then run `/run-ingest-spec` on this file.

**References:** MVP proposal (Pearson Skilling Suite FSD), `docs/WALKTHROUGH.md`, `ui.txt`.

---

## Features

### Learner – My Courses (dashboard)

**Name:** My Courses  
**Who:** Student / learner (already signed in; finished orientation or returning user)

**Goal:**  
The learner sees all training courses assigned to them in one place. They can find a course quickly, filter and sort the list, and start or continue learning.

**Flow:**

1. Learner signs in (or finishes orientation and taps **Go to My Courses**).
2. Learner lands on the **My Courses** page.
3. Learner sees their course cards (active, in progress, and completed).
4. Learner can open **Refine** to filter by status or change sort order.
5. Learner taps **Begin Course** on a new course, or **Resume** / **Resume Course** where they left off.
6. Learner goes into that course (course inside pages are a separate feature later).

**UI:**

- Page title or section: **My Courses**.
- **Course cards** in a list or grid. Each card shows:
  - Course name (e.g. certification track title).
  - Official exam / **VUE number** when the proposal gives one.
  - Short note like **Grade required for a certificate: 80%** (or the real passing rule for that course).
  - One main action: **Begin Course** if not started, or **Resume** / **Resume Course** if they already started.
- Courses can be from different vendors (e.g. CompTIA, Cisco, Microsoft, AWS, EC-Council) — show the title clearly on each card.
- **Refine** control (menu or panel) with:
  - **Filters by status:** In-Progress, Not Started, Done, Not Enrolled, Upgraded.
  - **Sort by:** Last enrolled, or Title (A–Z).
- Show a clear message when the list is loading, when it fails to load, and when there are no courses matching the filter.
- Use existing app header (learner name, help menu, sign out).

**Rules:**

- Only **signed-in learners** see this page.
- Each learner sees **only their own** enrolled / assigned courses (not other students’ courses).
- Filter and sort only change what is shown; they do not enroll the user in a new course from this page.
- **Begin** and **Resume** go to the correct course for that card.

**Out of scope (not part of this feature):**

- Applying to join the program (register flow — already built).
- Learner orientation screens (already built).
- Inside the course: lessons, videos, labs, notes, grades detail, practice exams, downloads (proposal sections 7 and 3.5–3.6).
- Admin or instructor screens (licenses, classes, managing students).
- Staff “view as student” switcher.
- CCX Coach schedule tools.

**Open questions:**

- Exact URL path for My Courses (e.g. `/courses` or `/my-courses`).
- Where enrollment data comes from first (mock API vs Django) and sample courses for demo.
- Should each card show a small **% completed** on this page, or only after opening the course?

---

_Add the next feature as another `###` section above this line when ready._