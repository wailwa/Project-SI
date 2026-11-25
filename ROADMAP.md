# London Student Living: beginner-friendly implementation roadmap

## Starting point and assumptions

The Project SI workspace was inspected on 25 November 2026. It was empty before this roadmap and is not a Git repository. Python 3.12.10 and Django 6.1.2 are available system-wide; there is no project virtual environment, settings, database, requirements file, source, or tests yet.

This plan assumes one person is doing analysis, design, coding, verification, report writing, and demo preparation for now. The official brief separately requires a team of four (five only for an existing PFE team). Treat the solo assumption as a workload plan, not an exemption; confirm the team rule and contribution-report expectations with the instructor. Follow the instructor's generative-AI rules: the specification warns improper use can result in a zero. Be able to explain every submitted design and code decision.

Use Windows PowerShell, Django with server-rendered templates, Django ORM/authentication, and SQLite initially. Use a project virtual environment, not global packages. Keep the first version compact: one Django project and a few apps grouped by responsibility. Add apps and models progressively. Deadline: **Tuesday, 19 January 2027**.

## How to use this roadmap

1. Work in order and do only the current task and prerequisites. Do not implement later stages early.
2. Each task has **Do**, **Check**, **Done when**, and **Learn** guidance. Checks are planned; this roadmap has not run them.
3. Run commands from the project root in an activated `.venv`. Resolve failures before advancing.
4. Track each requirement with **Not started**, **In progress**, **Implemented**, **Tested**, or **Completed**. Implemented means code exists; Tested means relevant checks passed; Completed includes documentation/demo readiness where relevant.
5. At milestones inspect `git status` and `git diff`. Never stage student documents, secrets, local databases, uploads, or virtual environments.
6. Automated and manual verification are planned project work; this roadmap itself has not created or run tests.
7. Resolve major ambiguities with the instructor. Until then, document reversible assumptions instead of inventing requirements.

## Scope and design questions

Required outcomes are: requirements/business rules, Merise CDM and derived LDM, UML, a browser application for accommodation/student/application/booking/agreement/finance/deposit/maintenance/complaints workflows, dashboards/reporting, a demonstration, and source plus README. Submit a LaTeX report approximately 15–20 pages and no more than 20 pages excluding appendix, with actual contribution breakdown; include a user manual of no more than 10 pages with screenshots as an appendix. The required demo covers application, booking, agreement, payment and maintenance.

The brief lists recommendations, map, virtual tour, e-signature, forecasting, multilingual UI and password reset as optional. Defer them until the required workflow, verification, report and demo are reliable.

Resolve these before fixing the model: (1) Is a bookable unit a bedroom, studio or whole flat? How are shared spaces represented without double-counting capacity? (2) Can one application lead to multiple offers/bookings? How are ranked choices and declined offers treated? (3) Which roles may review applications, approve guarantors, edit rates, record payments, deduct deposits and close occupancy? (4) Can agreements have multiple occupants? (5) How are weekly/monthly billing periods, partial periods, discounts and billable counts calculated? (6) What is the complaint workflow? (7) Is recording Right to Rent checks expected in the demo? Model only agreed coursework scope; do not claim legal compliance.

Record decisions in `docs/requirements.md` and `docs/design-decisions.md`.

## Stage 0 — Establish the project safely (25–29 Nov)

### 0.1 Create and activate a virtual environment
- **Do:** In PowerShell at `D:\Project SI`, run `python -m venv .venv`, then `\.venv\Scripts\Activate.ps1` (from project root use `\.venv\Scripts\Activate.ps1`). If activation is blocked, follow IT/instructor guidance; avoid changing machine-wide policy.
- **Check:** `python --version`; `python -m pip --version`. Confirm paths refer to `.venv`.
- **Done when:** Dependencies can be isolated to this project.
- **Learn:** A virtual environment keeps this project’s packages separate from other Python work.

### 0.2 Install and verify Django
- **Do:** Run `python -m pip install --upgrade pip`, then `python -m pip install "Django==6.1.2"`. Use another version only if the instructor specifies it and record the choice.
- **Check:** `python -m django --version`; `python -c "import django; print(django.get_version())"`.
- **Done when:** Both show the selected version inside `.venv`.
- **Learn:** `python -m pip` installs into the interpreter currently active.

### 0.3 Record dependencies and ignore local artifacts
- **Do:** Create `requirements.txt` with the selected Django version. Create `.gitignore` for `.venv/`, `__pycache__/`, `*.py[cod]`, `.env`, `db.sqlite3`, `media/`, `staticfiles/`, `.pytest_cache/`, and editor/OS clutter.
- **Check:** Read both files; after Git setup, confirm database, media and environment files are ignored.
- **Done when:** Setup is repeatable and private/local artifacts are excluded.
- **Learn:** Dependency declarations and ignore rules help reproducibility and protect data.

### 0.4 Create the minimal Django skeleton
- **Do:** Run `git init` after confirming the project root. Run `django-admin startproject config .`; create `README.md`, `docs/`, and `tests/`. Do not create every app now.
- **Check:** `python manage.py check`; run `python manage.py runserver`, view the local starter page, stop with Ctrl+C, and inspect `git status --short`.
- **Done when:** The starter app runs and only intended files exist.
- **Learn:** The project holds site settings/routes; apps will contain feature areas.

### 0.5 Save the setup milestone
- **Do:** Add setup/run instructions to README. Review staged files and commit: `git add .gitignore requirements.txt README.md config manage.py docs tests`; `git commit -m "Set up Django project"`.
- **Check:** `git status --short`; `git log -1 --oneline`.
- **Done when:** A clean recoverable baseline exists.
- **Learn:** Commits are checkpoints; they do not replace file review or backups.

**Checkpoint:** Stop until setup runs from the documented instructions.

## Stage 1 — Requirements and database design (30 Nov–6 Dec)

### 1.1 Create a traceable requirements list
- **Do:** Create `docs/requirements.md`. Give each requirement an ID, brief source/page, mandatory/optional priority, actor, planned workflow and status. Include non-functional requirements, deliverables and demo requirements.
- **Check:** Compare it against every specification section, including submission and assessment pages.
- **Done when:** Each required item maps to an implementation workflow or document.
- **Learn:** Traceability makes omissions and scope creep visible.

### 1.2 List actors, use cases and permissions
- **Do:** List student, accommodation officer, residence manager, finance officer, reception staff and maintenance staff/provider. For each, document allowed tasks and data scope. Draft a use-case diagram.
- **Check:** Ensure every required workflow has an actor and sensitive actions have an authorized role.
- **Done when:** Role rules are explicit before templates hide or reveal controls.
- **Learn:** Permissions must be enforced on the server; hiding a link alone is not security.

### 1.3 Write business rules and state transitions
- **Do:** Create `docs/business-rules.md`. Number rules for application review/decisions, offers, date overlap, unit availability, agreement lifecycle, check-in/out, invoices, partial payments, deposits, maintenance blocks and role permissions. Sketch valid status changes.
- **Check:** Walk the required demo using only the rules; each transition needs actor, initial state, action, new state, and date/financial condition.
- **Done when:** No core workflow depends on an unstated transition or formula.
- **Learn:** Explicit transitions prevent contradictory records.

### 1.4 Identify entities and attributes before Django models
- **Do:** Draft identifiers, attributes, constraints and relationships in plain language. Candidate entities: Residence, Building, Floor, AccommodationUnit, AccommodationType, Facility, Rate, UnitStatusHistory/AvailabilityBlock, Student, University, EmergencyContact, Document, Guarantor, Application, ApplicationPreference, Booking, Agreement, AgreementOccupant, Inspection/InspectionItem, Invoice/PaymentDue, Payment, PaymentAllocation, SecurityDeposit/DepositTransaction, MaintenanceRequest, WorkOrder, Complaint, User/Role, AuditEvent. This is a candidate list, not a command to create every table.
- **Check:** Ask for each fact: is it reusable reference data, a changing fact, or a historical event? Give each fact one clear home.
- **Done when:** Required facts and their ownership/optionality are understood.
- **Learn:** Normalization reduces duplication; event/history records preserve changes that matter.

### 1.5 Draw the Merise CDM
- **Do:** Create `docs/diagrams/cdm.mmd` or instructor-approved format. Show entities, identifiers, associations, cardinalities and participation. Note shared-flat and multi-occupant assumptions.
- **Check:** Trace one complete student journey through it and confirm every cardinality against the written rules.
- **Done when:** It explains the business domain without Django-specific details.
- **Learn:** A CDM is a conceptual model, not a table list or class diagram.

### 1.6 Derive the LDM
- **Do:** Create `docs/diagrams/ldm.md` or diagram plus table catalogue: columns, SQL-like types, PK/FK, nullability, unique constraints and indexes. Resolve N:M associations into junction tables. Document booking overlap and financial integrity rules that require transactional application logic.
- **Check:** Every LDM table maps to a CDM entity/association or justified technical need. Verify partial payment allocations and history are supported.
- **Done when:** The relational design is implementable and retains required history.
- **Learn:** The LDM is relational; Django models will later map to ORM classes.

### 1.7 Prepare UML and review design consistency
- **Do:** Create use-case and UML class diagrams. Add sequence diagrams for application→booking and payment or maintenance if required/time permits. Record decisions/unknowns. Compare names and cardinalities across CDM, LDM and UML.
- **Check:** Trace all mandatory requirements to design elements; label assumptions clearly.
- **Done when:** Design artifacts are consistent and reviewable before full model implementation.
- **Learn:** UML class diagrams describe software structure and are not interchangeable with the CDM.

**Checkpoint:** Requirements, business rules, CDM, LDM and UML tell one consistent story. Resolve blocking questions before modeling.

## Stage 2 — Django foundation and access control (7–10 Dec)

### 2.1 Choose app boundaries and user strategy
- **Do:** Use a small structure such as `accounts`, `accommodation`, `applications`, `agreements`, `finance`, `operations`, `dashboard`, or fewer where clearer. Choose Django User with groups/permissions or a justified custom user model. If custom, configure it before initial migrations.
- **Check:** `python manage.py check`; inspect `INSTALLED_APPS`, URLs and authentication settings.
- **Done when:** User strategy is fixed before domain migrations.
- **Learn:** Changing a custom user model after migrations is disruptive.

### 2.2 Configure templates, static/media and local settings
- **Do:** Configure shared templates, static CSS, timezone, private media uploads, login/logout URLs and environment-based secrets. Add a shared page shell, navigation and messages.
- **Check:** Render a simple template and load its CSS; confirm no secret is hard-coded.
- **Done when:** Shared layout works and uploaded files are distinct from static assets.
- **Learn:** Templates render HTML; static files are app assets, media files are user uploads.

### 2.3 Add roles and protected views
- **Do:** Create groups/permissions for roles and protect views server-side. Use Django’s password handling; never store passwords yourself.
- **Check:** Create fictional student/staff accounts and try direct URL access with the wrong role.
- **Done when:** Unauthorized access is denied even when URL is typed manually.
- **Learn:** Navigation visibility is not access control.

### 2.4 Create foundational migrations and tests
- **Do:** Register useful foundational models in admin. Run `python manage.py makemigrations`, inspect output, then `python manage.py migrate`. Add a public-page and permission test using Django’s test runner.
- **Check:** `python manage.py showmigrations`; `python manage.py test`; sign into local `/admin/`.
- **Done when:** A clean database can be built from migrations and the repeatable test command works.
- **Learn:** Migrations are versioned schema changes; don’t delete them casually.

### 2.5 Commit foundation
- **Do:** Review diff and commit `Add Django foundation and roles`.
- **Check:** `git status --short` is clean.
- **Done when:** Foundation is a recoverable milestone.

## Stage 3 — Residence inventory and availability (11–18 Dec)

### 3.1 Implement the first domain models
- **Do:** Add only reviewed Residence, Building, Floor, AccommodationUnit, AccommodationType and Facility models. Use constraints, relationships and readable labels.
- **Check:** `python manage.py makemigrations`; inspect migration; `python manage.py migrate`; `python manage.py check`.
- **Done when:** Location hierarchy and bookable unit meaning are represented correctly.
- **Learn:** A foreign key expresses many-to-one; many-to-many relationships need an association.

### 3.2 Build inventory forms and pages
- **Do:** Add staff-only create/edit/list/detail pages for residences and units, with validation and search/filter by borough, residence, type and status.
- **Check:** Create/edit/search fictional records; submit invalid fields; try unauthorized access.
- **Done when:** Staff can maintain and find reference data through the browser.
- **Learn:** Django Forms validate submitted data before save.

### 3.3 Add rate periods and cost estimates
- **Do:** Add rate amount using decimal type, currency, billing unit (week/month/defined period), effective dates, included bills, and agreed discount rules. Write a reusable cost-estimate function and show deposit separately.
- **Check:** Verify one/multiple periods and boundary dates against hand calculations; ensure UI names the billing unit.
- **Done when:** Estimate is reproducible with no ambiguous period assumption.
- **Learn:** Use decimal arithmetic for money rather than binary floats.

### 3.4 Add availability history and date blocks
- **Do:** Store unit status changes and date-specific unavailability (repair/maintenance etc.). Add a reusable availability query/service.
- **Check:** Verify blocked dates are excluded, open dates remain searchable, and old status changes remain visible.
- **Done when:** Availability is period-aware and history is retained.
- **Learn:** One current-status field cannot represent all historical/date-specific availability.

### 3.5 Build accommodation search
- **Do:** Add student-facing search for borough/postcode, residence, budget, type, bathroom, facilities, accessibility, arrival date and stay length. Validate filters and show estimate.
- **Check:** Use sample inventory; test each filter and blocked periods.
- **Done when:** Students see only plausible options for the requested period.

### 3.6 Verify and commit inventory
- **Do:** Add model, rate, availability and permission tests. Run `python manage.py test`; manually create inventory and search dates; commit `Add accommodation inventory and availability`.
- **Done when:** Inventory is a verified vertical slice (model through page).

## Stage 4 — Student profile, applications and booking (19–27 Dec)

### 4.1 Add student profile and private supporting documents
- **Do:** Link student profile to login. Add contact, university/course, student number, academic period, arrival date and emergency contact. Store document metadata and files with size/type checks; keep uploads private.
- **Check:** Create/update fictional profile; test required/optional data, invalid dates, file restrictions, and cross-student access.
- **Done when:** Students access only their own profile/documents; authorized staff access defined records.
- **Learn:** An account authenticates a person; the profile stores accommodation-related information.

### 4.2 Add applications and ranked choices
- **Do:** Add application form with sought type, preferred residence/borough, arrival date, period, indicative budget and preferences. Add ranked choice rows if design confirms multiple choices. Allow staff to enter offline applications if required.
- **Check:** Submit single/multiple choices; verify rank uniqueness and date/budget validation.
- **Done when:** The request and each preference are recorded without duplicating application data.

### 4.3 Add completeness and officer decisions
- **Do:** Determine required fields/documents from agreed rules. Show missing items. Add officer review, comments, statuses (incomplete, under review, accepted, rejected, wait-listed, withdrawn), decision date/reason, and status history. Record who made sensitive decisions.
- **Check:** Walk allowed/invalid transitions; student cannot change officer decisions; rejection retains date/reason.
- **Done when:** Staff process applications and students see their own status/history.

### 4.4 Convert accepted application into a booking
- **Do:** Implement offer and confirmation. Re-check availability at confirmation and perform related writes in a database transaction. Prevent overlapping confirmed bookings for unit and student.
- **Check:** Confirm successful booking; attempt unit and student overlaps and adjacent dates; verify a failure leaves no partial allocation.
- **Done when:** Booking constraints are enforced server-side, not just in search results.
- **Learn:** Search results can become stale; the critical availability check must occur during confirmation.

### 4.5 Add student history and notifications
- **Do:** Show application/booking history and a simple in-app notification/message for important changes. Avoid external email until required.
- **Check:** Trigger a decision and confirm only the correct student sees it.
- **Done when:** Important progress is visible and access-scoped.

### 4.6 Verify and commit
- **Do:** Test profile privacy, completeness, ranks, decisions, overlap and transactional failure. Run tests and perform application→review→offer→confirmation; commit `Add student application and booking workflow`.
- **Done when:** Core application-to-booking works end-to-end with failure paths.

## Stage 5 — Agreement and occupancy inspections (28 Dec–3 Jan)

### 5.1 Store agreement terms and versions
- **Do:** Link agreement to booking, unit and occupants. Store version, dates, statuses, rent/payment terms, included services and deposit. Preserve amendments rather than overwriting accepted terms.
- **Check:** Amend a sample agreement and verify old version remains traceable.
- **Done when:** Finance can rely on a specific accepted agreement version.

### 5.2 Add occupants and Right to Rent fields if confirmed
- **Do:** Support multiple occupants if needed. If instructor confirms the check is in scope, record date, method, result and evidence reference with restricted access. Do not claim broader legal compliance.
- **Check:** Verify occupants and evidence permissions.
- **Done when:** Model matches confirmed coursework scope.

### 5.3 Record check-in condition and key handover
- **Do:** Add inspection and checklist items for accommodation/furniture/equipment, comments/photos and key/access-card handover. Distinguish initial and departure condition.
- **Check:** Add checklist results and ensure private photos are not publicly served.
- **Done when:** Staff can record arrival condition and handover.

### 5.4 Record check-out and preparation
- **Do:** Record condition, damage/missing items, key return and closeout checks. Require check-out and preparation completion before returning a unit to availability.
- **Check:** Attempt premature release (must remain blocked); finish steps and verify next period eligibility.
- **Done when:** Occupancy closure is recorded and follows availability rules.

### 5.5 Verify and commit
- **Do:** Test version/history, inspections, permissions and release rules; run tests and perform booking→agreement→check-in→check-out; commit `Add agreements and occupancy inspections`.

## Stage 6 — Finance and deposits (4–8 Jan)

### 6.1 Generate payment dues from agreement
- **Do:** Create due records with amount, due date, covered period and line items. Document partial-period calculations. Keep amounts due distinct from payments received.
- **Check:** Hand-calculate short/multi-period examples and date boundaries.
- **Done when:** Every due amount follows documented agreement terms.

### 6.2 Add invoices and print view
- **Do:** Add invoice identifier and student/unit/period/amount/due/status. Add search/filter. Start with printable HTML; only add PDF export if required/time permits.
- **Check:** Filter and inspect print preview for legibility and correct values.
- **Done when:** Staff can find and print/export without altering finance records.

### 6.3 Record payments and allocations
- **Do:** Add payment amount/date/method/reference/recording staff and allocation rows between payments and dues. Allow partial payments. Derive balance = due − valid allocations. Use decimal fields, transactions and traceable corrections/reversals.
- **Check:** Exact, partial, multi-invoice, overpayment and invalid allocations; confirm balances and history.
- **Done when:** Outstanding balances reconcile and can be explained from allocations.
- **Learn:** A payment and its allocation are different facts; both sides may be many-to-many.

### 6.4 Track deposit lifecycle separately
- **Do:** Record deposit required/received, deductions with reasons, authorization, refund and actual amount returned. Do not mix deposit with rent.
- **Check:** Full refund, partial deduction, outstanding balance deduction; verify rent ledger stays distinct.
- **Done when:** Deposit history is auditable independently.

### 6.5 Add finance pages and verify
- **Do:** Add role-protected lists and student account summary, upcoming/unpaid/partial/paid/overdue status, and a printable receipt for each payment.
- **Check:** Test due-date boundaries and account privacy; run finance tests; walk invoice→payment→receipt→balance.
- **Done when:** Finance figures reconcile and are visible only to permitted users.

### 6.6 Commit finance
- **Do:** Review calculations and permissions, run tests and commit `Add finance and deposit tracking`.

## Stage 7 — Maintenance and complaints (9–12 Jan)

### 7.1 Create maintenance requests
- **Do:** Add unique request number, student, residence/unit/shared area, category, description, urgency, photo and timestamps; use the statuses from the brief.
- **Check:** Student creates own request; staff can log offline report; test unrelated-user access.
- **Done when:** Request is searchable, attributable and correctly scoped.

### 7.2 Add assignment, work order and availability block
- **Do:** Add technician/provider, planned date, diagnosis, work, duration, observations, resolution date and status history. Let manager block a unit for work that makes it unusable.
- **Check:** Walk lifecycle states and confirm date search respects a blocking repair.
- **Done when:** Work history and availability agree.

### 7.3 Add feedback and overdue identification
- **Do:** Let student confirm resolution or provide feedback. Flag overdue only using an explicit target/rule; do not invent an SLA.
- **Check:** Verify student feedback and staff filters for open/overdue work.
- **Done when:** Manager can identify unresolved work and student can respond.

### 7.4 Add a basic complaint workflow
- **Do:** Because details are sparse in the brief, implement agreed minimum fields: type, student, related residence/unit, description, date, status, assignee, response/resolution notes and history. Mark assumed statuses in design docs.
- **Check:** Submit, assign, resolve, search and verify permissions/history.
- **Done when:** Complaints are traceable without inventing elaborate policy.

### 7.5 Verify and commit operations
- **Do:** Test transitions, permissions, assignments and blocking dates; run request→work→feedback walkthrough; commit `Add maintenance and complaint workflows`.

## Stage 8 — Dashboards and reporting (13–14 Jan)

### 8.1 Define metric formulas first
- **Do:** Create `docs/reporting-metrics.md`: usable/occupied/available/reserved units, occupancy rate, application counts/conversion, upcoming/overdue balances and open/overdue incidents. Define period, numerator and denominator.
- **Check:** Hand-calculate sample data and compare to queries.
- **Done when:** Each dashboard number has an explainable formula.

### 8.2 Build role dashboards
- **Do:** Show accommodation officer’s application counts, manager’s unit/arrival/departure/incident data, finance’s due/payment/balance data, and student’s status/due/request/messages. Enforce role scope.
- **Check:** Sign in as each fictional role, compare known records, probe privacy.
- **Done when:** Correct role sees relevant, authorized summary.

### 8.3 Add filters, tables and charts
- **Do:** Filter by residence, borough, type, period and status. Deliver accurate tables/indicators first; add occupancy and application charts if time allows. Label axes and units.
- **Check:** Compare filters to records and verify empty states.
- **Done when:** Required reports are filterable and demonstrable.

### 8.4 Verify and commit reporting
- **Do:** Test formulas/role filters, inspect dashboards and commit `Add dashboards and reporting`.

## Stage 9 — Integration and quality pass (15–16 Jan)

### 9.1 Prepare repeatable fictional demo data
- **Do:** Add a Django management command or fixture for fictional residences, units, staff/student accounts and workflow examples. Never use real student personal data.
- **Check:** Load into a clean dev DB twice safely; confirm no partial or duplicate records.
- **Done when:** Demo starts from a known state.

### 9.2 Rehearse the required end-to-end demo
- **Do:** Write a script: student submits application → officer reviews → booking confirmed → agreement recorded → invoice/payment tracked → maintenance submitted/resolved → dashboard reflects records.
- **Check:** Run from a clean start and note failures/confusing screens.
- **Done when:** Sequence is repeatable without editing DB by hand mid-demo.

### 9.3 Cover critical rules and permissions
- **Do:** Ensure tests cover completeness/decisions, overlap, blocked units, agreement lifecycle, allocations/balances, deposit separation, maintenance and role permissions. Test invalid dates/fields and direct URLs.
- **Check:** Run `python manage.py test` and manually probe highest-risk cases.
- **Done when:** Important business rules are verified, not only the happy path.

### 9.4 Review usability and freeze scope
- **Do:** Improve labels, errors, navigation, empty states and responsive layout. Avoid broad rewrites. After 16 Jan, add only fixes blocking mandatory requirements, demo or setup. Record limitations honestly.
- **Check:** Follow the demo cold and compare implementation to `docs/requirements.md`.
- **Done when:** Remaining work is documentation/package and critical fixes only.

## Stage 10 — Report, manual and submission (17–19 Jan)

### 10.1 Write and inspect the LaTeX report
- **Do:** Cover objectives/requirements, actors/business rules, CDM, LDM/normalization, UML, architecture, implemented workflows, verification and limitations. Stay within 20 pages excluding appendix. State actual contributions truthfully; resolve solo/team conflict with instructor.
- **Check:** Compile, count pages, inspect diagrams/layout, and ensure claims match the application.
- **Done when:** Analysis/design is clear and no features, tests or contributions are fabricated.

### 10.2 Add user manual appendix
- **Do:** Keep within 10 pages. Explain implemented login, search, application, review, booking, agreement/inspection, finance, maintenance and dashboards. Capture real screenshots; redact credentials and personal data.
- **Check:** Follow each instruction in the app and confirm screenshots still match.
- **Done when:** A new user can perform documented tasks.

### 10.3 Finish README and required `readme.txt`
- **Do:** Document Python version, venv, install, migration, demo-data setup, local demo accounts, launch, test command and limitations. Include the required `readme.txt`; no secrets.
- **Check:** Follow instructions in a fresh environment; run `python manage.py check` and `python manage.py test`.
- **Done when:** Another person can set up and run the project from the submission.

### 10.4 Package and submit
- **Do:** Include code, migrations, templates/static, diagrams, report/manual and README. Exclude `.venv`, secrets, private uploads, caches and unintended DB files unless requested. Verify submission destination and submit by 19 January 2027.
- **Check:** Inspect package file list, launch once more and rehearse demo.
- **Done when:** Submission matches instructions and demo works from documented steps.

## Solo schedule and fallback rules

| Dates | Focus | Exit condition |
|---|---|---|
| 25–29 Nov | Setup | Minimal Django app runs and baseline is versioned. |
| 30 Nov–6 Dec | Requirements/design | CDM/LDM/rules/UML are reviewable. |
| 7–10 Dec | Foundation | Authentication and server-side role checks work. |
| 11–18 Dec | Inventory | Inventory, rates and period availability work. |
| 19–27 Dec | Applications | Reviewed application can become a valid booking. |
| 28 Dec–3 Jan | Agreements | Agreement and inspections support occupancy lifecycle. |
| 4–8 Jan | Finance | Dues, allocations, balances and deposit history reconcile. |
| 9–12 Jan | Operations | Maintenance and basic complaints are traceable. |
| 13–14 Jan | Reporting | Role dashboards and formulas are explainable. |
| 15–16 Jan | Integration | Demo and critical checks are stable; scope freezes. |
| 17–19 Jan | Submission | Report, manual, source and rehearsal are complete. |

If behind, simplify styling and defer every optional feature first. Keep all mandatory workflows demonstrable at a basic level. Do not sacrifice design deliverables, permissions, financial correctness, report/manual or demo rehearsal for decorative polish. Capture screenshots as features stabilize.

## First session checklist

- [ ] Confirm `D:\Project SI` is the intended root and review current files.
- [ ] Confirm team requirement with instructor given the solo planning assumption.
- [ ] Complete tasks 0.1–0.3 only.
- [ ] Start and verify the minimal project in task 0.4.
- [ ] Review Git state before making the initial commit.
- [ ] Stop and resolve setup issues before starting database design.
