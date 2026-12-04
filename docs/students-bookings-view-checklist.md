# Student and booking app: view checklist

This is a planned view/page list, not a requirement to create every page as a separate function. Use Django forms for validation, protect staff actions with permissions, and keep multi-record business rules in services.

## `students` app

### Student-facing views

- [ ] `profile_detail` — show the signed-in student’s profile.
- [ ] `profile_update` — update contact, university/course, study period, arrival and emergency-contact details.
- [ ] `document_list` — list the student’s own uploaded documents and review status.
- [ ] `document_upload` — upload a requested document for the signed-in student.
- [ ] `document_download` — authorize and serve a private document; never expose uploaded files by guessable public URL.
- [ ] `guarantor_list` / `guarantor_create` / `guarantor_update` — maintain guarantor contact details if students are allowed to do so; attach a guarantor to an application in the booking/application workflow.

### Staff-facing views

- [ ] `student_list` — search/filter students by name, email, university and profile completeness.
- [ ] `student_detail` — view one student’s profile, applications and document status, subject to role permissions.
- [ ] `document_review` — approve, reject or request an update; record reviewer, date and notes.
- [ ] `university_list` / `university_detail` — search and view reference records.
- [ ] `university_create` / `university_update` / `university_deactivate` — maintain university reference data if staff are authorized to manage it.
- [ ] `guarantor_detail` and `guarantor_document_review` — view guarantor information/evidence and review it in the context of the relevant application.

## `bookings` app

The current app contains both `Application` and `Booking` models, so it should cover both workflows until/unless the project is later split into separate apps.

### Student application views

- [ ] `application_list` — show only the signed-in student’s applications and current statuses.
- [ ] `application_create` — start an application with intended dates, budget and basic preferences.
- [ ] `application_update` — edit a draft/incomplete application; block edits after the appropriate workflow state.
- [ ] `application_submit` — validate completeness and submit for officer review.
- [ ] `application_detail` — show details, ranked choices, status history, missing documents and staff messages.
- [ ] `application_choice_add` / `application_choice_update` / `application_choice_remove` / `application_choice_reorder` — manage ranked preferences.
- [ ] `application_guarantor_attach` / `application_guarantor_remove` — link an existing guarantor and collect application-specific relationship details.
- [ ] `offer_detail` / `offer_accept` / `offer_decline` — student response to an accommodation offer. Add an `Offer` model before implementing these if offers are a distinct step, as the specification describes.

### Accommodation officer views

- [ ] `application_queue` — search/filter by status, date, residence/borough, accommodation type and completeness.
- [ ] `application_review` — inspect one application and its evidence.
- [ ] `application_decision` — mark incomplete, under review, accepted, rejected, wait-listed or withdrawn; capture decision date/reason and history.
- [ ] `application_request_update` — request missing information/documents and notify the student.
- [ ] `application_offer_create` — create/send an offer for an available unit and period, if using the offer workflow.
- [ ] `application_guarantor_review` — update the guarantor review status/notes for this application.

### Booking and occupancy views

- [ ] `booking_list` — student sees their bookings; authorized staff get a searchable/filterable portfolio view.
- [ ] `booking_detail` — show unit, student, dates, status and links to the originating application/offer.
- [ ] `booking_confirm` — confirm an accepted offer after rechecking date availability; call a transactional service.
- [ ] `booking_cancel` — cancel with a reason and retain status history.
- [ ] `booking_status_history` — show changes and the staff/student actor where appropriate.
- [ ] `arrival_departure_schedule` — staff view of upcoming arrivals and departures.

## Views should call these services

- `check_application_completeness(application)` — determine missing fields/documents.
- `record_application_decision(application, actor, status, reason, comment)` — validate transitions and write history.
- `create_offer(application, unit, rate, dates, actor)` — ensure the unit is available before the offer is sent.
- `confirm_booking(offer, actor)` — recheck unit/student overlap and create the booking atomically.
- `cancel_booking(booking, actor, reason)` — preserve history and apply the agreed cancellation rules.

## Important model prerequisites before booking views

- Add an `accommodation_unit` foreign key to `Booking` once the accommodation app and its bookable-unit model are designed. The current `Booking` model has dates and an application link but does not identify which room/studio was booked.
- Add a structured `Offer` model if students must accept/decline an offer before a booking is created.
- Replace `ApplicationChoice.preference` free text with links/fields for accommodation type, preferred residence/borough or specific unit after those reference models are designed.
- Add URLs, forms and templates for these views only as each workflow slice is implemented; the current `students` and `bookings` view modules are still scaffolds.
