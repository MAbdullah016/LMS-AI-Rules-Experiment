# Walkthrough: see every page

```bash
npm install
npm run student:dev     # test API (:3000) + Angular (http://localhost:4200)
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

Throughout the application the header shows just **Applicant** (never your name).

To see the "not eligible" version of page 2: stop the servers, then in `backend/applicants.json` set `"eligible": false` on the applicant and reload page 2.

## 2. Learner orientation (first login)
Reached by **signing in** (section 3): either with the account you just created (use your CNIC or email + the new password) or with a dev account. The header now shows the learner's **name**.
`/orientation/overview` → **Next** → `how-to-learn` → `support` → `start`. Use **Back** to go the other way.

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
