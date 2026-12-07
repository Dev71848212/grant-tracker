# Nonprofit Grant & Funding Tracker

## Forestview Enterprise Application Project

**Course:** CSC 4110 Software Engineering  
**Team:** Team 3  
**Team Members:** Haitham Muhsin, Muhammad Bazzi, Samuel Womack

---

## Document Control

**Document Title:** Nonprofit Grant & Funding Tracker Project Documentation  
**Project:** Forestview Enterprise Application Project  
**Course:** CSC 4110 Software Engineering  
**Document Owner:** Team 3  
**Current Version:** 1.1  
**Repository:** grant-tracker  
**Controlled Location:** GitHub `/docs/project-documentation.md`

### Revision History

| Version | Date | Description | Owner |
|---|---|---|---|
| 1.0 | October 2026 | Initial project documentation | Team 3 |
| 1.1 | October 28, 2026 | Added document control, revision history, and updated Forestview project documentation | Team 3 |

### Document Management

This document is maintained in the team's GitHub repository. Changes are version-controlled through Git commits. Jira is used as the system of record for project requirements, user stories, testing, sprint activities, and related project work.

---

## 1. Product Vision

The Nonprofit Grant & Funding Tracker is designed to help small nonprofit and community organizations organize the grant funding process in one centralized application.

The system helps users create organization profiles, prepare grant applications, save and edit drafts, track important grant deadlines and application statuses, and manage reporting and compliance requirements.

The goal is to reduce administrative work, prevent missed deadlines, and help nonprofit organizations remain organized throughout the grant lifecycle.

---

## 2. Mission

Our mission is to provide nonprofit organizations with a simple and organized platform for managing grant applications from initial preparation through reporting and compliance.

The Grant Tracker focuses on reducing repetitive administrative work while helping organizations spend more time serving their communities.

---

## 3. Business Problem

Small nonprofit organizations may manage grant information using separate documents, spreadsheets, emails, calendars, and reminders.

This creates several risks:

- Missing grant application deadlines
- Submitting incomplete applications
- Losing track of application status
- Missing reporting or compliance requirements
- Spending excessive staff time on administrative work

The Grant Tracker centralizes these activities into one application.

---

## 4. Project Declaration

### Feasibility

The Nonprofit Grant & Funding Tracker is feasible within the project schedule and available team resources. The application uses technologies familiar to the development team, including React, Vite, Django, Django REST Framework, SQLite, GitHub, and Jira.

The system is being developed incrementally through Scrum sprints so that core functionality can be implemented and tested in manageable stages.

### Added Value

The Grant Tracker provides value by centralizing activities that nonprofit organizations may otherwise manage across spreadsheets, documents, email, calendars, and other separate tools.

The application helps organizations reduce administrative work, organize grant applications, monitor deadlines, track application status, and manage reporting requirements from one system.

### Monetization

A future production version of the Grant Tracker could use a subscription-based software-as-a-service model. Small nonprofit organizations could receive basic grant tracking functionality, while larger organizations could subscribe to additional features such as expanded reporting, multiple users, additional storage, and advanced grant management tools.

The current CSC 4110 version is an academic prototype and does not process payments.

### Security

The system should protect nonprofit and grant-related information from unauthorized access or modification. Security considerations include input validation, controlled API access, secure handling of stored information, and protection of application data.

A future production deployment should add user authentication, authorization, HTTPS, secure production database configuration, environment-based secret management, regular backups, and additional security testing.

---

## 5. Core Product Features

### Grant Application Management

Users can:

- Create nonprofit client profiles
- Select an organization type
- Use a guided grant application template
- Save grant application drafts
- Retrieve previously saved drafts
- Edit existing grant drafts

### Grant Tracking & Deadlines

Users can:

- Add grant deadlines
- View upcoming deadlines
- Track application status
- Update applications through statuses such as:
  - Researching
  - Drafting
  - Submitted
  - Awarded
  - Declined

### Reporting & Compliance

Users can:

- Create reporting requirements
- Assign reporting due dates
- Track incomplete requirements
- Mark reporting requirements as complete

---

## 6. Customer Risks Addressed

### Missing Application Deadlines

**Risk:** Organizations may lose the opportunity to compete for funding.

**Grant Tracker Response:** Centralizes grant deadlines and upcoming due dates.

### Incomplete Applications

**Risk:** Missing information or required documentation may result in rejection.

**Grant Tracker Response:** Provides guided application templates and saved drafts to help organize applications.

### Poor Grant Tracking

**Risk:** Organizations may lose track of applications or fail to follow up.

**Grant Tracker Response:** Tracks applications from Researching through Submitted, Awarded, or Declined.

### Failure to Meet Grant Requirements

**Risk:** Organizations may lose funding, face repayment requirements, or become ineligible for future grants.

**Grant Tracker Response:** Provides reporting deadlines, compliance tracking, and completion status management.

### Limited Staff and Resources

**Risk:** Staff may spend excessive time performing administrative work instead of serving their communities.

**Grant Tracker Response:** Centralizes grant information and reduces repetitive manual work.

---

## 7. Technical Architecture

The Grant Tracker uses a client-server architecture.

### Frontend

- React
- Vite
- HTML
- CSS
- JavaScript

### Backend

- Django
- Django REST Framework
- REST API

### Data Storage

- SQLite persistent database

### Development & Project Management

- Git
- GitHub
- Jira
- Scrum

The React frontend communicates with the Django backend through REST API requests. The backend processes requests and stores persistent Grant Tracker information in the database.

---

## 8. Development Methodology

Team 3 uses Scrum to organize development.

Project work is managed in Jira using:

- Epics
- User Stories
- Tasks
- Bugs
- Story Points
- Sprint Goals
- Sprint Boards
- Sprint Reports
- Burndown Charts

The workflow is:

**To Do → In Progress → In Review → Done**

---

## 9. User Guide

### Creating a Client Profile

1. Open the Grant Tracker.
2. Enter the organization name.
3. Select an organization type.
4. Enter the organization's mission.
5. Enter the target population.
6. Enter contact information.
7. Select **Create Client Profile**.

### Creating a Grant Application

1. Create or select a client profile.
2. Open the Guided Grant Application.
3. Enter the requested grant information.
4. Continue through each step of the guided form.
5. Review the entered information.
6. Save the grant draft.

### Editing a Grant Draft

1. Locate the Saved Grant Drafts section.
2. Select **Edit Draft**.
3. Update the desired information.
4. Select **Update Grant Draft**.
5. Verify that the updated information remains saved.

### Undoing and Redoing a Grant Edit

1. Open the **Saved Grant Drafts** section.
2. Select **Edit Draft** on a saved grant.
3. Change the information and select **Update Grant Draft**.
4. Select **Undo** on the saved grant to restore the previous saved version.
5. Select **Redo** if you want to apply the change again.

Undo and Redo help users recover from mistakes without having to retype their grant information. Previous versions are stored in the database.

### Tracking Grants

Users can record grant deadlines and monitor the current application status.

Supported application statuses include:

- Researching
- Drafting
- Submitted
- Awarded
- Declined

### Reporting & Compliance

Users can create reporting requirements, assign due dates, monitor incomplete requirements, and mark requirements as completed.

---

## 10. Licensing and Use

The Grant Tracker is an academic software project developed by Team 3 for CSC 4110 Software Engineering at Wayne State University.

The application is intended for educational and demonstration purposes.

---

## 11. Disclaimer and Indemnification

The Grant Tracker is a project-management and organizational tool. It does not guarantee grant eligibility, approval, funding, or regulatory compliance.

Users remain responsible for verifying grant requirements, submission deadlines, application information, reporting obligations, and compliance requirements with the appropriate funding organization.

Team 3 and the developers of the Grant Tracker are not responsible for missed funding opportunities, rejected applications, incorrect information entered by users, missed deadlines, or other losses resulting from use of the application.
