# Grant Tracker Phase 3 — User Guide Addendum (DRAFT)

**Course:** Wayne State University CSC 4110  
**Team:** Team 3  
**Features:** CR-1 (`TC-53`), CR-2 (`TC-54`), CR-3 (`TC-55`)  
**State:** Guide for the tested PR #6 branch; not proof the features are merged into `main`.

## Start the development app on your Mac

1. In Terminal window A: `cd ~/grant-tracker/backend && source venv/bin/activate && python manage.py migrate && python manage.py runserver`
2. In Terminal window B: `cd ~/grant-tracker/frontend && npm install && npm run dev`
3. Open the Vite local address shown by Terminal (usually `http://localhost:5173/`). Select or create an organization.
4. Use example/test records only for screenshots; do not put personal client data in evidence.

## CR-3 — Add photo filenames and test Undo/Redo

1. Open **Guided Grant Application** for the selected organization.
2. Fill required fields in Steps 1 and 2. On **Step 3**, enter filenames in **Photo Filenames**, one per line, such as `front.jpg` and `back.jpg`.
3. Continue to Step 4 and select **Save Grant Draft**. The Saved Grant Drafts list should show the original filenames in order. This is evidence screenshot **#7**.
4. Select **Edit Draft**, change one filename (`back.jpg` → `updated.jpg`), and save again.
5. Select **Undo** on the saved draft. The list should return to `front.jpg`, `back.jpg` in the original order. Capture evidence **#8**. Use **Redo** to verify it restores the changed list if desired.
6. These are filename records, not image file uploads. The list is stored in SQLite and the undo/redo state is persisted. Do not confuse browser refresh with an undo action.

## CR-2 — Export saved grants to JSON

1. In **Saved Grant Drafts**, select **Export JSON** for the current organization.
2. Open the downloaded file named `grant-tracker-client-<id>.json` in a code editor.
3. Verify fields: `schema_version`, `client`, `count`, `grants`. At least one `grants` entry should include `grant_title`, `status`, `deadline`, and any `photo_filenames`.
4. Capture the file visibly open as evidence screenshot **#6** (include the app/editor window and file identity where possible).
5. An organization with no grants yields an empty `grants` list with `count: 0`.

## CR-1 — Escalate a grant and review its notification

1. In Saved Grant Drafts, change the grant's status to **Under Review**.
2. Select **Escalate for Admin Review**. The grant should be marked **Escalated**.
3. Escalation creates a saved administrator notification. Django staff can review it under the Django Admin site's **Admin Notifications**, or `GET /api/admin/notifications/` while logged in as staff. Capture the real escalated grant and notification as evidence screenshot **#4**.
4. Only an authenticated Django staff user can submit `POST /api/grants/<id>/resolve/`. That sets the grant to **Resolved** and records staff/time on the notification. There is no separate coordinator login or in-app administrator resolution page in the current student UI.
5. An anonymous or non-staff `POST` to `/api/grants/<id>/resolve/` must be refused with HTTP **403**. Capture a real response as evidence screenshot **#5**. You can test using `curl -i -X POST http://127.0.0.1:8000/api/grants/REPLACE_ID/resolve/` from a terminal after creating a real escalated grant. Replace `REPLACE_ID` with the actual grant ID.
6. Escalated and Resolved grants are read-only through the normal API. Django staff can reopen a resolved grant via Django Admin. Deleting an organization containing a locked grant is blocked.

## Staff login and security

For a local demonstration, a trusted teammate with control over the local Django installation may set up a local staff/superuser account through Django's standard administration. Do not share passwords or use a production account in screenshots. The existing demonstration API is not complete end-user authorization: do not deploy these endpoints to a public internet-facing system with real client data.

## Tests and troubleshooting

- Backend all: `cd ~/grant-tracker/backend && python manage.py test clients -v 1`
- CR-1: `python manage.py test clients.tests.test_phase3_escalation -v 2`
- CR-2: `python manage.py test clients.tests.test_phase3_json_export -v 2`
- CR-3: `python manage.py test clients.tests.test_phase3_photo_api clients.tests.test_phase3_photo_memento -v 2`
- Frontend: `cd ~/grant-tracker/frontend && npm run lint && npm run build`
- If a requested URL is missing, ensure the correct Git branch (`TC-53-grant-escalation-contingency`) and that Django and Vite are both running. If the photo field is missing, ensure commit `a18b586` is present locally.

## Limitations and adaptations

This UI is for Grant Tracker, while the source Phase 3 RFP describes SafeZone incident reports. The app stores photo **filenames**, not uploaded images; exported data is filtered by client but not ownership-authorized. CR-1 and CR-2 do not implement every State/Observer or export Strategy abstraction proposed earlier. This addendum documents implemented behavior rather than future architectural plans.
