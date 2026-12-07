# Nonprofit Grant & Funding Tracker

Team 3 – CSC 4110 Software Engineering

A web application that helps nonprofit staff create client profiles, write grant applications with a guided template, track deadlines and application status, and manage post-award reporting requirements.

- **Frontend:** React 19 + Vite (`frontend/`)
- **Backend:** Django 6.1 + Django REST Framework (`backend/`)
- **Database:** SQLite
- **Documentation:** [`docs/`](docs/README.md)

## Features

| Area | What it does | Jira |
| --- | --- | --- |
| Client profiles | Create a profile, pick an organization type, switch between saved organizations | TC-17, TC-18 |
| Guided grant template | 4-step application with guidance tailored to the organization type | TC-19 |
| Drafts | Save, reopen and edit drafts; saving twice updates the same draft | TC-20 |
| Deadlines | Add a deadline to any grant; view all upcoming deadlines in one place | TC-16, TC-22, TC-26 |
| Application status | Researching, Drafting, Submitted, Awarded, Declined | TC-16, TC-23 |
| Reminders | In-app banner for unsubmitted grants due within 7 days | TC-52 |
| Reporting | Requirements with due dates for awarded grants; mark complete; view incomplete | TC-24, TC-27, TC-28, TC-29 |
| Persistence | All data stored in the database and reloaded from it | TC-25, TC-31 |
| Performance | Filtering done in the database; load-time tests | TC-30, TC-40, TC-45 |
| Responsive layout | Navigation, forms and tables adapt to phone screens | TC-32 |
| Accessibility | Labels, keyboard focus, skip link, screen-reader messages, AA contrast | TC-33 |

## Running the project

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000/api/`. Optional settings (secret key, debug, allowed hosts, CORS, time zone) can be set in `backend/.env`; see `backend/.env.example`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. To use a different API address, copy `frontend/.env.example` to `frontend/.env` and change `VITE_API_URL`.

## Testing

### Backend tests (Metrics 1–5)

```bash
cd backend
python manage.py test clients -v 2
```

Each metric test prints its result, for example:

```
[METRIC] draft_save_success_rate: 5/5 = 100.0% (target 100%)
```

| Test file | Covers |
| --- | --- |
| `test_metric1_draft_save.py` | Metric 1 / Test 1 (TC-36, TC-41), IR3, IR4 |
| `test_metric2_deadlines.py` | Metric 2 / Test 2 (TC-37, TC-42), IR5, ER1 |
| `test_metric3_status.py` | Metric 3 / Test 3 (TC-38, TC-43), IR6 |
| `test_metric4_reporting.py` | Metric 4 / Test 4 (TC-39, TC-44), IR7, ER2–ER4 |
| `test_metric5_performance.py` | Metric 5 / Test 5 (TC-40, TC-45), NFR1 |
| `test_reminders.py` | Deadline reminders (TC-52) |
| `test_persistence.py` | IR8, NFR2 |
| `test_profiles.py` | IR1, IR2 |

### Browser page-load test (Metric 5)

With the backend and `npm run dev` running:

```bash
cd frontend
npm install --no-save playwright
npx playwright install chromium
npm run measure
```

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET, POST | `/api/clients/` | List or create client profiles |
| GET, PUT, PATCH, DELETE | `/api/clients/<id>/` | One client profile |
| GET, POST | `/api/grants/?client=<id>&status=<status>` | List (filtered) or create grant drafts |
| GET, PUT, PATCH, DELETE | `/api/grants/<id>/` | One grant draft, including `deadline` and `status` |
| GET | `/api/grants/upcoming/?client=&days=&include_overdue=true` | Open grants with deadlines, soonest first |
| GET | `/api/reminders/?client=<id>` | Unsubmitted grants due within 7 days |
| GET, POST | `/api/reporting/?grant=&client=&incomplete=true` | List or create reporting requirements |
| GET, PUT, PATCH, DELETE | `/api/reporting/<id>/` | One reporting requirement |
| POST | `/api/reporting/<id>/complete/` | Mark complete (`{"is_complete": false}` reopens) |

## Project structure

```
backend/
  clients/            models, serializers, views, urls, admin
  clients/tests/      automated metric and requirement tests
  config/             Django settings and root URLs
frontend/
  src/api.js          all API calls
  src/ClientContext.jsx   saved profiles and the selected organization
  src/GrantTemplate.jsx   guided application and saved drafts
  src/pages/          Deadlines and Reporting pages
  src/components/     layout, navigation, reminder banner, shared UI
  scripts/            page-load measurement
docs/                 project documentation, diagrams, metrics
```

## Phase 2 — Design Patterns and Testing

We added three design patterns to improve the Grant Tracker.

### Design Patterns

1. **Memento:** Saves previous grant versions so users can Undo and Redo changes. Revision history is stored in SQLite.
2. **Strategy:** Separates deadline reminder rules into overdue, due-today, and future-deadline strategies.
3. **Factory Method:** Creates different grant-writing guidance for nonprofit, student, community, and general organizations. The new guidance API is implemented in the backend; frontend integration still needs verification.

### Testing Results

- 60 backend pytest tests passed.
- 96% backend application-code coverage.
- The required coverage minimum is 80%.
- Coverage excludes test files and migrations.

To reproduce the tests:

```bash
cd backend
source venv/bin/activate
python -m pip install pytest pytest-django pytest-cov
python -m pytest clients/tests --ds=config.settings --cov=clients --cov-report=term
python -m coverage report --omit='*/tests/*,*/migrations/*'
```

### Phase 2 Documentation

- [Architecture Overview](docs/ARCHITECTURE_OVERVIEW.md)
- [UML Class Diagram](docs/diagrams/WHOLE_APP_CLASS_DIAGRAM.md)
- [Sequence Diagrams](docs/diagrams/SEQUENCE_DIAGRAMS.md)
- [Three Design Pattern Cards](docs/PATTERN_CARDS_ALL_THREE.md)
- [Coverage Report](docs/phase2-coverage.txt)
- [User Guide](docs/project-documentation.md#9-user-guide)
