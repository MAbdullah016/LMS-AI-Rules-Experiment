# Admin Portal (Skilling Administrator)

Built: **M1 Home** (`/home`) and the staff course view (`/courses/:courseId`) with the Multi-Role Course View Switcher.
Not built yet: License inventory, Instructors, Students, Courses, Classes, Applications, Cohorts & capacity (shown in the
sidebar as "Soon").

Sign in, forgot password, reset password and the course pages are shared with the student portal (`shared/features`).
This app only decides where each role lands (`app.config.ts`).

```bash
npm run admin:dev     # test API + this app on http://localhost:4201
```
Dev admin account (test API): `admin@example.com` / `Admin@123`.
