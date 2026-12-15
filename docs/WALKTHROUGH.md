# Walkthrough: see every page

```bash
npm install
npm run dev:all         # test API (:3000) + student portal (:4200) + admin portal (:4201)
# or one portal at a time:  npm run student:dev   |   npm run admin:dev
```

Pages are protected by guards, so you reach them by going through the flow (typing a later URL sends you back).
If a page shows "No route for …", the test API is running an older copy of the code: stop `npm run student:dev` (Ctrl+C) and start it again.
Use a **new CNIC each time** you register (a repeated CNIC / email / mobile is rejected, which is a feature). To start clean,
stop the servers and delete the `backend/` folder.

## 1. Application (no account needed) — the app opens here
| # | Page | URL | What to do |
|---|---|---|---|
| 1 | Register | `/apply/register` | Fill every field. Sample: CNIC `35202-1234567-1`, Email `you@example.com` (Mobile is optional, e.g. `0300-1234567`), then pick an option in each dropdown. Try a bad CNIC or an empty field first to see the errors. |
| 2 | Eligibility | `/apply/eligibility` | Shown automatically after Register. Click **Start needs assessment**. |
| 3 | Needs assessment | `/apply/needs-assessment` | Answer the 12 questions (**Next**, **Back**). **Finish** on the last one. |
| 4 | Placement | `/apply/placement` | Click **Confirm enrolment**. |
| 5 | Enrol | `/apply/enrol` | "You are in!". Click **Create password**. |
| 6 | Create password | `/apply/create-password` | Choose a password (8+ characters, a letter and a number) and confirm it. You are then sent to **Sign in**. |

Throughout the application the header shows just **Applicant** (never your name), and the sidebar shows the **Application status**: *Not submitted* on the Register page, then *Eligible*, *Placed*, *Enrolled* (or *Not eligible* / *Waitlisted*, drawn outlined) as you go.

To see the "not eligible" version of page 2: stop the servers, then in `backend/applicants.json` set `"eligible": false` on the applicant and reload page 2.

## 2. Learner orientation (first login)
Reached by **signing in** (section 3): either with the account you just created (use your CNIC or email + the new password) or with a dev account. The header now shows the learner's **name**.
`/orientation/overview` → **Next** → `how-to-learn` → `support` → `start`. Use **Back** to go the other way.

## 3a. My Courses and the course page (learners)
Sign in as a learner (`learner@example.com` / `Learner@123`), finish the orientation with **Go to My Courses**, or open **My Courses** from the header menu.

| Page | URL | What to do |
|---|---|---|
| My Courses (not certificate-eligible) | `/courses` | Banner "You are not eligible for a certificate". Try **Refine** (status filters, sort), and **View Course**. |
| My Courses (certificate-eligible) | `/courses` | Stop the API, create `backend/learner-courses.json` with the content below, restart, reload: the banner turns into "You meet certificate criteria… Get Certified!". |
| Course outline | `/courses/ccs-100` | Expand / collapse lessons, **Expand all**, the Course Tools and Handouts sidebar. Other tabs are disabled until those pages exist. |

```json
{ "courses": [ { "course_id": "ccs-100", "title": "Generative AI Fundamentals CCS-100", "code": "CCS-100", "publisher": "Pearson",
  "ends_on": "2026-06-30", "enrolled_at": "2026-05-07T00:00:00.000Z", "status": "IN_PROGRESS", "certificate_eligible": true } ] }
```
Links that point at pages not built yet (Resume course, lessons, Get Certified!, View grades, Bookmarks, Launch tour) show a "not built yet" note.
The orientation only appears on a learner's first sign-in; after **Go to My Courses** they go straight to My Courses.

## 3. Sign in, forgot password, reset password
| Page | URL | What to do |
|---|---|---|
| Sign in | `/sign-in` (or header menu → Sign in) | After creating a password you land here with a confirmation. Use your CNIC or email + that password. Dev accounts: `learner@example.com` / `Learner@123` goes to the orientation. `admin@example.com` / `Admin@123` shows a "portal not built" notice. A wrong password shows an error. |
| Forgot password | `/forgot-password` ("Forgot password?" link) | Enter `learner@example.com` → "Check your email". |
| Reset password | `/reset-password?token=…` | The test API cannot send email: **copy the link printed in the terminal running the API**, open it, choose a password with 8+ characters, a letter and a number. Then sign in with it. |

## 4. The header menus (every page)
- **?** → Knowledge Center, Contact Support (open in a new tab).
- **Name ▾** (or **Guest ▾** before sign-in) → Sign in, or Sign out when signed in.
- Try the keyboard: Enter / ↓ to open, ↑ ↓ to move, Esc to close.

## 5. Admin portal (staff) — http://localhost:4201
Sign-in is shared; each portal sends each role to its own home.

| Page | URL | What to do |
|---|---|---|
| Sign in | `/sign-in` | `admin@example.com` / `Admin@123` goes to **Home**. A learner signing in here sees "This account belongs to the Learner portal" with a link (and an admin signing in on :4200 gets the reverse). |
| M1 Home | `/home` | Try **This week / Last month / Last quarter**: the counts, class schedule and calendar change. "New students registered" counts applications registered in that period (register someone in the student portal and reload). The sidebar items other than Home are shown as "Soon". |
| Course (staff view) | `/courses/ai-900` | Click a class code in **Class schedule** (or use the Back link to return). |

### The view switcher (on the course page, staff only)
The **View as** button, top right of the course page:
- **Staff** (default): your own view. Nothing is completed, and a **CCX Coach** tab appears (disabled until that page exists).
- **Specific student**: choose a learner from the list (Sara, Bilal, Hira); the page shows that learner's progress and "Pick up where you left off". A banner says who you are viewing as, with **Back to staff view**.
- **Honor user**: a standard learner with no progress, and no staff tools.

Learners never see the switcher. Instructors can use the same switcher on a course page once the instructor portal exists (it is the same shared page).
