# TC-54 — CR-2 JSON Grant Export

## Purpose
A grant reviewer can click **Export JSON** in **Saved Grant Drafts** to download
JSON for the currently selected organization, including an empty export when no
saved grants exist. The file is named `grant-tracker-client-<id>.json`.

## API
`GET /api/grants/export/?client=<positive integer>`

- Requires `client`; missing/malformed/zero -> HTTP 400.
- Unknown client -> HTTP 404.
- Existing client with no grants -> HTTP 200 with `count: 0, grants: []`.
- Successful response `Content-Type: application/json`.
- Returns `schema_version: 1`, `client`, `count`, and a `grants` array sorted by `id`.

Each grant has: `id`, `client`, `grant_title`, `deadline`, `status`,
`problem_statement`, `goals`, `target_population`, `planned_activities`,
`budget_summary`, `evaluation_plan`, `photo_filenames`, `created_at`, `updated_at`.

- `deadline`: ISO 8601 date `YYYY-MM-DD` or `null`.
- `created_at`, `updated_at`: ISO 8601 datetime strings with timezone offset.
- `photo_filenames`: JSON array of strings, empty if no photos.
- No client contact email, revision snapshots, or internal history are exported.

## Scope/security note
The `client` parameter limits records to a selected client. **This is not an
access-control boundary.** The current educational API does not enforce user
ownership/authentication. Real deployments need authentication, object-level
authorization, and potentially data minimization before exposing exports.

## Verification
`python manage.py test clients.tests.test_phase3_json_export -v 2`
Then run full backend coverage and frontend `npm run lint && npm run build`.
Manually verify clicking **Export JSON** with a selected client, inspect the
saved file, and repeat for an empty client.
