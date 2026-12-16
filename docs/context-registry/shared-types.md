# Shared types (Rules)

Maps to reference role **shared-types**: `shared/types/` and wire contracts in `shared/api/`.

## Rules

- Types only in `shared/api/` — no runtime logic.
- No Angular imports in `shared/types/` or `shared/api/`.
- Validation rules that operate on wire shapes live in `shared/validation/schemas/` and `shared/validation/rules/` (framework-free so the mock API can import them).

## Exports

Consumed via path aliases in `tsconfig.json`: `@lms/types`, `@lms/api`, `@lms/validation`.