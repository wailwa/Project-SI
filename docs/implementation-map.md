# London Student Living — app, model, view and service map

This is the proposed implementation inventory for the project specification. It describes the target scope; it does not mean every item should be built now. Complete and review the CDM/LDM and business rules before implementing domain models. Prefer a small, coherent set of apps and vertical feature slices.

## Current repository baseline

- `accounts` exists with `User`, `Notification`, `AuditLog` and `Favourite` models; login/registration, shortcut and notification views; and temporary templates.
- `accounts/services.py` exists but is currently empty.
- `students` exists as an app scaffold; its models, views and templates still need to be designed.
- No accommodation, application, occupancy, finance, operations or reporting app exists yet.

## Proposed app structure

| Django app | Responsibility | Status |
|---|---|---|
| `accounts` | Authentication, staff/student roles, notifications, favourites and audit records | Started |
| `students` | Student profile, university, emergency contact, supporting documents and guarantors | Scaffold only |
| `accommodation` | Residences, locations, units, facilities, rates and availability | Not created |
| `applications` | Applications, preferences, review decisions, guarantor link and accommodation offers | Not created |
| `occupancy` | Confirmed bookings, agreements, occupants, check-in/out and inspections | Not created |
| `finance` | Payment schedules, invoices, payments, allocations, receipts and deposits | Not created |
| `operations` | Maintenance requests, work orders, service providers and complaints | Not created |
| `reporting` | Role dashboards, metrics, filters and report export | Not created |

Eight apps is a proposed grouping, not a requirement. Keep dashboards in `reporting`; don’t create a separate app for every page. Django’s built-in groups and permissions can support authorization alongside the project’s user role field.

## Models by app

### `accounts`

- **Already present:** `User` (email login and role), `Notification`, `AuditLog`, `Favourite`.
- Keep notification read state and audit history; use Django permissions/groups for server-side authorization.
- Do not add a separate `Role` table unless roles need to be managed as reference data. The current role choices can remain choices while the role set is fixed.

### `students`

- `StudentProfile` — one-to-one with `User`; contact address, university, student number, course/programme, level, academic period and intended arrival date.
- `University` — name, address and website.
- `EmergencyContact` — contact name, relationship and contact details, linked to a student profile.
- `StudentDocument` — document type, private file location, upload date and review status. Keep uploaded evidence out of Git and protect downloads.
- `Guarantor` — contact details, address and relationship to the student.
- Add `AcademicPeriod` only if periods are maintained as reusable reference data rather than simple labels/dates.

### `accommodation`

- `Residence` — code, name, address, borough, postcode, coordinates, telephone/email, manager and active status.
- `Building`, `Floor` and possibly `Flat` — represent the physical hierarchy where present.
- `AccommodationUnit` — the actual bookable room/studio/space, with code/number, type, capacity, area, accessibility, furniture, description, photos and location links.
- `AccommodationType` — single, en-suite, studio, shared-flat room, capacity and standard features.
- `Facility` — shared or unit facility; use a many-to-many relationship if a facility can apply to multiple residences/units.
- `Rate` — residence/type (and, if needed, unit), amount, currency, billing unit, effective dates, included bills and discount conditions.
- `UnitAvailabilityBlock` — date range and reason a unit cannot be offered, including maintenance/preparation periods.
- `UnitStatusHistory` — from/to status, timestamp, actor and reason; retain status changes.

**Design decision to settle:** define exactly what is bookable in a shared flat. A practical starting point is that `AccommodationUnit` represents the bookable space and can optionally belong to a `Flat`; avoid counting both the flat and its rooms as available capacity. If whole-flat bookings are required, explicitly model how those conflict with room bookings.

### `applications`

- `Application` — student, received channel, intended dates/period, budget, completeness and current status.
- `ApplicationPreference` — ranked residence/borough/type/unit choices; unique rank per application.
- `ApplicationStatusHistory` — prior/new status, decision date, reason/comment and staff actor.
- `ApplicationGuarantor` — join between application and guarantor, including verification status and review notes; supports reuse of a guarantor across applications.
- `Offer` — offered unit/rate/dates, sent/expiry dates and accepted/declined/expired status. Needed if offers are a distinct student decision before booking.

Keep status values as choices unless staff must configure them in reference tables. An accepted application should not silently become an occupied booking; record the offer/confirmation path.

### `occupancy`

- `Booking` — confirmed unit, student/application or accepted offer, start/end dates and status. Enforce overlap rules in application logic and protect confirmation with a transaction.
- `Agreement` — booking, version, sent/accepted/active/completed/cancelled status, term dates, rent/billing terms, deposit and included services.
- `AgreementAmendment` (or versioned agreement records) — amendment history without overwriting previously accepted terms.
- `AgreementOccupant` — join between agreement and each occupant/student.
- `RightToRentCheck` — per adult occupant, date, method, result and evidence reference only if confirmed in project scope.
- `Inspection` — booking/unit, check-in or check-out type, date, staff member and comments.
- `InspectionItem` — condition of a room/furniture/equipment item, notes and optional photo.
- `AccessItemHandover` — keys/access cards issued and returned, if multiple items need tracking; otherwise keep simple handover fields on the inspection.

### `finance`

- `PaymentDue` — amount and due date for a period covered by an agreement.
- `Invoice` and, if itemized charges are needed, `InvoiceLine` — student/unit/period, line items, amount and status.
- `Payment` — amount, date, method, reference and staff member who recorded it.
- `PaymentAllocation` — amount of a payment applied to a due/invoice; supports partial payments and many-to-many allocations.
- `Receipt` — immutable receipt number/reference and payment link, or a generated print view if a separate stored receipt record is unnecessary.
- `SecurityDeposit` — deposit due/received and lifecycle, separate from rent.
- `DepositTransaction` — receipt, refund or deduction with amount, reason, date and authorizing staff member.

Outstanding balance should be derived from due amounts minus valid allocations, not maintained as a separately editable number. Use decimal money fields and transactions for critical allocation/refund operations.

### `operations`

- `MaintenanceRequest` — unique number, student, residence/unit/shared area, category, description, urgency, photo and status.
- `WorkOrder` — assignment to technician/provider, planned intervention, diagnosis, work performed, duration, observations and resolution date.
- `MaintenanceStatusHistory` — status transitions, actor, timestamp and notes.
- `MaintenanceFeedback` — student resolution confirmation or feedback.
- `ServiceProvider` — only if external provider contact details need to be maintained separately from staff users.
- `Complaint` — student, category/type, related residence/unit, description, status, assigned staff and response/resolution record.
- `ComplaintStatusHistory` — history if complaint status transitions need an audit trail.
- `IncidentCategory` / `ComplaintType` — make these models only if authorized staff need to maintain categories; otherwise use choices initially.

The specification describes maintenance in detail but gives fewer complaint workflow rules. Keep complaint states and transitions minimal and document assumptions.

### `reporting`

- **No reporting models are needed initially.** Build read-only queries and views over the operational records.
- Add a saved-report or snapshot model only if the user must save/export report runs for later retrieval; this is not required by the brief.

## Views/pages by app

Views should accept/validate requests and call domain services for multi-step rules. Use Django forms and generic class-based views for ordinary CRUD where that keeps code simpler. Apply role checks on every protected view.

### `accounts`

- Register student; sign in; sign out.
- Show/update the signed-in user’s account basics if needed.
- List/add/edit/remove personal favourites.
- List notifications; mark one/all read.
- Audit log: staff/admin read-only search/detail, if exposed outside Django admin.

### `students`

- Student profile view/edit; student application history.
- Staff student search/list/detail with filters.
- University list/detail and authorized create/edit/search/print.
- Supporting-document upload/list and restricted staff review/download.
- Guarantor list/detail and authorized verification actions.

### `accommodation`

- Residence list/detail/create/edit/deactivate and print/search/filter.
- Building/floor/flat/unit CRUD and detail pages.
- Accommodation type and facility management.
- Rate list/create/edit with effective-period filters.
- Student multi-criteria search and availability results.
- Unit availability/status history and date blocks; staff add/remove block with reason.

### `applications`

- Student application create/edit/submit/detail/list.
- Student ranked preference editor and completeness/missing-document view.
- Officer queue/list/detail, search/filter, comments and decision actions.
- Guarantor review/request-more-information/accept/reject.
- Offer create/send/detail; student accept/decline; application status history.

### `occupancy`

- Booking list/detail and staff search/filter.
- Offer confirmation to booking; authorized cancellation/changes with history.
- Agreement generate/detail/send/accept/status/amendment history.
- Occupant management and Right to Rent record pages if in scope.
- Check-in preparation, inspection checklist/photos and key handover.
- Check-out inspection, damage/missing-item record and occupancy-closeout checklist.

### `finance`

- Agreement payment schedule, due list and invoice list/detail.
- Filter by student, residence, period, status and due date; printable/export view.
- Student account ledger and balance detail.
- Staff record payment, allocate across dues, correct/reverse with trace, and print receipt.
- Deposit detail, deduction/refund decision and transaction history.

### `operations`

- Student maintenance request create/list/detail and feedback.
- Staff request queue/detail, filters, assignment and work-order update.
- Manager schedule intervention, mark unit unavailable, resolve/close request.
- Complaint create/list/detail, assignment, status update and resolution record.

### `reporting`

- Role-specific dashboard pages for accommodation officer, residence manager, finance officer and student.
- Occupancy, application/booking, finance and maintenance reports with residence/borough/type/period/status filters.
- Table and indicator views first; charts and print/export where required.

## Services/domain functions

Keep services as ordinary Python functions in each app’s `services.py` only when they hold reusable business rules or coordinate multiple writes. Don’t make one service per template or wrap simple model saves unnecessarily.

| App | Suggested service functions |
|---|---|
| `accounts` | `create_notification(...)`; `record_audit_event(...)`; use existing `AuditLog.create_log` as the starting point. |
| `students` | `update_student_profile(...)`; `record_document_review(...)`; `link_guarantor_to_application(...)` if it enforces rules. |
| `accommodation` | `search_available_units(filters)`; `unit_is_available(unit, start, end, exclude_booking=None)`; `estimate_stay_cost(rate, start, end)`; `record_status_change(...)`; `block_unit_availability(...)`. |
| `applications` | `check_application_completeness(application)`; `submit_application(...)`; `record_application_decision(...)`; `create_offer(...)`; `respond_to_offer(...)`. |
| `occupancy` | `confirm_booking(offer, ...)` with transactional overlap recheck; `create_agreement_from_booking(...)`; `record_check_in(...)`; `complete_check_out(...)` with preparation/inspection checks. |
| `finance` | `build_payment_schedule(agreement)`; `create_invoice(due)`; `record_payment(...)`; `allocate_payment(payment, due, amount)`; `get_outstanding_balance(due)`; `close_deposit(...)`. |
| `operations` | `create_maintenance_request(...)`; `assign_work_order(...)`; `resolve_maintenance_request(...)`; `block_unit_for_maintenance(...)`; `update_complaint_status(...)`. |
| `reporting` | `get_occupancy_summary(filters)`; `get_application_summary(filters)`; `get_finance_summary(filters)`; `get_operations_summary(filters)`. |

Names are starting points, not fixed APIs. Keep transactional rules in the service layer, validate user input in forms, and enforce permissions in views (and where appropriate in queryset scoping).

## Shared rules to account for in design and implementation

- A unit cannot have conflicting confirmed occupancy periods; availability is checked again during booking confirmation.
- Unit maintenance/unavailability blocks affect offers and search results for the matching dates.
- Application, offer, agreement, payment and maintenance status changes retain their history where the brief requires traceability.
- A student cannot hold incompatible confirmed bookings for overlapping periods.
- Agreement and inspection history remains available after checkout.
- Payments may be partial and may be allocated across dues; corrections must not erase financial history.
- Deposits are separate from rent and ordinary payments.
- A unit cannot become offerable until checkout and required preparation finish.
- Role access is enforced server-side, not only by hiding navigation links.

## Suggested build order

1. Review requirements/business rules and settle shared-flat, offer/booking, permissions and billing-period questions.
2. Complete CDM/LDM and required UML before adding domain models.
3. Finish the accounts foundation and student profile.
4. Build accommodation inventory/rates/availability.
5. Build application review, offers and booking confirmation.
6. Add agreement and check-in/out inspections.
7. Add finance and deposit tracking.
8. Add maintenance and basic complaints.
9. Add dashboards/reporting, then complete demo/report/manual deliverables.

This inventory is based on the project specification. Optional enhancements (recommendations, map, virtual tour, e-signature, forecasting, multilingual UI and password reset) are deliberately excluded from the required app/model list.
