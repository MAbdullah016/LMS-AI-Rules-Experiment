# shared/api — contracts, not code

This folder answers **"what shape does data have?"** — it never performs a
request. That is deliberately a different job from `shared/services/`:

| Folder | Answers | Contains |
|---|---|---|
| `shared/api/` | "What shape is this?" | Envelope contract, request/response models (types only) |
| `shared/services/` | "How do we ask for it, and who asks?" | `api_url.ts` (WHERE), `request/httpClient.ts` (HOW), `handlers/` (WHAT) |

- **`contracts/`** — the envelope every handler returns:
  `{ status: 'success', data }` or `{ status: 'error', code, message }`.
- **`request-models/`** — what a handler *sends* (e.g. `RegisterApplicantRequest`).
- **`response-models/`** — what a handler *receives* in `data`.

Entity shapes (Applicant, Placement, Enrolment…) live in `shared/types/`.

Everything here is `interface`/`type` only. If runtime code ever lands in this
folder, it has drifted into the wrong layer.
