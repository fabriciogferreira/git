# Gap seed — TV-274

- status: `ready`
- measured_at: 2026-12-22T10:54:33
- tip: `654d4de4f4887c3382683cfb6fc41d8f0c5a2fff`
- api_main: `/home/fabricio/git/televisao/televisao-api`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/televisao/televisao-tv-274/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/televisao/televisao-tv-274/worktree/git/televisao/cards/TV-274`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `televisao-api` (pest, changed, 9 path(s))
  - `app/Policies/ClinicPolicy.php`
  - `app/Services/ConsultationScheduleService.php`
  - `tests/Feature/Clinic/ClinicShowTest.php`
  - `tests/Feature/Consultation/ConsultationIndexTest.php`
  - `tests/Feature/Consultation/ConsultationShowTest.php`
  - `tests/Feature/Consultation/ConsultationStoreByStoreTest.php`
  - `tests/Feature/Consultation/ConsultationStoreTest.php`
  - `tests/Policy/Consultation/ConsultationStorePolicyTest.php`
  - `tests/Unit/Services/ConsultationWebSocketRecipientResolverTest.php`
- `televisao-front` (front, changed, 3 path(s))
  - `.env.local`
  - `tests/consultation-checkout.test.ts`
  - `tests/consultations/store-consultations-scheduling.test.tsx`
- `televisao-meet-front` (front, clean, 0 path(s))
- `televisao-meet-core` (front, clean, 0 path(s))
- `televisao-front-e2e` (e2e_tv_front, changed, 2 path(s))
  - `tests/helpers/store.ts`
  - `tests/tv-274-store-consultations.spec.ts`
- `televisao-meet-front-e2e` (e2e_tv_meet, clean, 0 path(s))

## App files (api-main change-set)

- `app/Policies/ClinicPolicy.php`
- `app/Services/ConsultationScheduleService.php`

## Tests (change-set, every repo)

### `televisao-api` / `tests/Feature/Clinic/ClinicShowTest.php` (pest)
- **describe:** successes
- **it:** successfully shows a clinic
- **it:** successfully shows the clinic balance to the super
- **it:** does not show the clinic balance to clinic users
- **describe:** permissions
- **it:** forbids store users from viewing a clinic
- **it:** allows non-store roles to view a clinic

### `televisao-api` / `tests/Feature/Consultation/ConsultationIndexTest.php` (pest)
- **describe:** successes
- **it:** successfully lists consultations with default pagination and sorting
- **it:** includes doctor user data when consultation has assigned doctor
- **it:** includes the actual start and end timestamps
- **describe:** clinic admin
- **it:** lists only consultations from the same clinic
- **it:** shows the stored total_value and clinic_net_value to the clinic
- **it:** excludes consultations from other clinics
- **it:** filters consultations by doctor
- **it:** lists consultations created by a store for the clinic
- **describe:** doctor
- **it:** lists only consultations assigned to the authenticated doctor
- **it:** excludes consultations from other doctors
- **it:** lists only unassigned consultations when can_pick is true
- **it:** shows the doctor net value on unassigned consultations when can_pick is true
- **it:** excludes assigned consultations when can_pick is true
- **it:** includes unassigned store consultations when can_pick is true
- **describe:** patient
- **it:** lists only consultations belonging to the authenticated patient
- **it:** excludes consultations from other patients
- **describe:** filters
- **it:** applies ascending sorting when direction is provided
- **it:** sorts by created_at when sortBy is provided
- **it:** applies pagination using page and limit query params
- **it:** applies expected_started_at_from and expected_started_at_until filters
- **it:** accepts valid can_pick boolean query values
- **describe:** fails
- **it:** returns validation error when can_pick is not a valid boolean value
- **it:** returns validation error when can_pick is null
- **it:** returns validation errors when query filters are invalid
- **describe:** permissions
- **it:** successfully lists consultations for any authenticated role

### `televisao-api` / `tests/Feature/Consultation/ConsultationShowTest.php` (pest)
- **describe:** successes
- **it:** successfully shows a consultation
- **it:** includes previous_eye_exam for clinic users when present
- **it:** includes previous_eye_exam for the assigned doctor when present
- **it:** omits previous_eye_exam for patient users
- **it:** allows a doctor to show a consultation with no assigned doctor
- **it:** allows a doctor to show a consultation assigned to them
- **it:** shows a store-created consultation to the clinic with origin data
- **it:** allows a doctor to show a consultation assigned to another doctor
- **describe:** financial values
- **it:** shows the stored total_value and clinic_net_value to the clinic even if the clinic value changes
- **it:** shows only doctor_net_value to the assigned doctor
- **it:** hides doctor_net_value from a doctor not assigned to the consultation
- **it:** shows doctor_net_value to a doctor on an unassigned consultation request
- **it:** hides every financial value from the patient
- **it:** shows every financial value to the super admin

### `televisao-api` / `tests/Feature/Consultation/ConsultationStoreByStoreTest.php` (pest)
- **describe:** successes
- **it:** stores a consultation linked to the authenticated store and the selected clinic
- **it:** stores a consultation for the store of the authenticated store collaborator
- **it:** reuses the existing patient when the cpf already exists
- **it:** stores the selected clinic value split by the branch percentages exposing only the total to the store
- **it:** notifies the store users, the clinic users and the available doctors in real time
- **it:** keeps clinic consultations on the clinic of the authenticated collaborator
- **describe:** fails
- **it:** requires a valid clinic
- **it:** rejects clinics without a completed registration
- **it:** rejects deleted clinics
- **it:** does not accept the doctor, the store or the creator from the payload
- **it:** returns a validation error when the clinic already has a consultation at the time
- **it:** rejects a second store booking on the same clinic slot after the first succeeds
- **it:** stores a consultation in an adjacent time slot
- **it:** allows the same time slot on another clinic
- **it:** forbids store users without a store
- **describe:** access to store consultations
- **it:** lists only the consultations created by the store of the authenticated user
- **it:** lists nothing for store users without a store
- **it:** shows only consultations created by the store
- **it:** does not allow the store to update or delete its consultations
- **it:** forbids a store collaborator from updating or deleting the store consultation
- **it:** forbids showing a consultation created by another store
- **it:** hides clinical and net financial data when the store shows its consultation
- **it:** forbids store users from clinical and meeting consultation actions
- **it:** blocks an incomplete store from consultation scheduling routes

### `televisao-api` / `tests/Feature/Consultation/ConsultationStoreTest.php` (pest)
- **describe:** successes
- **it:** successfully stores a new consultation
- **it:** does not send email notifications when creating a patient without email
- **it:** reuses the existing patient when the cpf already exists
- **it:** successfully stores a consultation without note
- **it:** successfully stores a consultation without patient email
- **it:** successfully stores a consultation in an adjacent time slot
- **it:** successfully stores a consultation when another clinic has the same time slot
- **it:** rejects a second clinic booking on the same slot after the first succeeds
- **describe:** fails
- **it:** returns validation errors when top-level fields are invalid
- **it:** returns validation errors when user fields are invalid
- **it:** returns validation error when patient email is already taken
- **it:** returns validation error when expected_started_at falls within an existing consultation
- **it:** returns validation error when expected_ended_at falls within an existing consultation
- **it:** returns validation error when the new consultation engulfs an existing one
- **it:** does not create a patient when the schedule conflicts
- **describe:** financial values
- **it:** stores the clinic value split by the branch percentages and logs the percentages used
- **it:** keeps the parts summing the total with the rounding difference on the branch
- **it:** stores no values when the clinic has no consultation value
- **it:** blocks creation when the main branch percentages are not configured
- **describe:** permissions
- **it:** returns forbidden when the authenticated user cannot create consultations
- **it:** successfully stores a consultation when the authenticated user is a clinic admin
- **it:** successfully stores a consultation when the authenticated user is a clinic collaborator

### `televisao-api` / `tests/Policy/Consultation/ConsultationStorePolicyTest.php` (pest)
- **it:** allows a linked store user to create consultations
- **it:** forbids an unlinked store user from creating consultations
- **it:** allows a store user to view only consultations created by their store
- **it:** forbids store users from updating or deleting their consultations
- **it:** allows the clinic to view a consultation created by a store
- **it:** forbids store users from meeting and checkout actions

### `televisao-api` / `tests/Unit/Services/ConsultationWebSocketRecipientResolverTest.php` (pest)
- **it:** resolves and deduplicates every consultation stakeholder
- **it:** includes only online confirmed or administratively approved doctors in available consultation notifications
- **it:** notifies other online approved doctors when a consultation is accepted
- **it:** includes the creating store users and excludes other stores

### `televisao-front` / `tests/consultation-checkout.test.ts` (unit)
- **describe:** checkout access
- **it:** lets the assigned doctor enter even while the clinic is still in the call
- **it:** shows a disabled action until the doctor has left or the call has ended
- **it:** hides checkout after the persisted completion, even after reloading data
- **it:** denies patients, other clinics and other doctors
- **describe:** checkout draft restoration
- **it:** isolates drafts by consultation and user
- **it:** restores only drafts based on the current saved examination

### `televisao-front` / `tests/consultations/store-consultations-scheduling.test.tsx` (unit)
- **describe:** store consultation form
- **it:** keeps the clinic selector off the clinic scheduling form
- **describe:** store CPF lookup
- **it:** returns the registered patient for a known CPF
- **it:** surfaces a missing patient as 404
- **it:** surfaces lookup failures that are not a missing patient
- **it:** shows the registered patient instead of the registration fields
- **it:** asks for name and optional email when the CPF is not registered
- **describe:** store consultation view
- **describe:** store consultation blocked paths

### `televisao-front-e2e` / `tests/tv-274-store-consultations.spec.ts` (playwright)
- **describe:** TV-274 store consultations
- **test:** store admin schedules, views, and cannot open edit
- **test:** store collaborator opens consultations and is blocked from edit

## Notebook titles

- Caderno — index
- notebook_id: `01a217ec-0888-7330-9ca7-531615b35f0e`
- default_page_id: `11667`
- pages: **1**
- [Página principal](./11667-p-gina-principal.md) (`11667`)

## project.md excerpt

```markdown
# TV-274 — Consultas - Validar permissões e implementar testes do agendamento pela loja

_Dumped at 2026-12-22T09:38:55-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a217ec-0787-7349-8e66-66fdc96d6e53`
- code: `TV-274`
- parent_id: `01a217d4-de6e-71ca-8531-712ea73f581b`
- funnel: `728` Dev - Tele.Visão

## Description

[REFACTOR] Card referente a uma `refatoração` do projeto.

Exemplo para título:
- PaymentService - Remover duplicação de código.
- Geral - Trocar Bootstrap por TailwindCSS

## Current funnel step

- `4150` Em andamento (catalog: **Em andamento**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`728`)._

### This funnel (`728` Dev - Tele.Visão)

- **Feature** (`id` 1457, `project_funnel_id` 728)
- **Web** (`id` 1454, `project_funnel_id` 728)
- **Loja** (`id` 1767, `project_funnel_id` 728)

## Docs form (Finalize)

_No docs form on Dev - Tele.Visão (Finalize does not require pre-qa-docs.json)._

## Parent

- parent_id: `01a217d4-de6e-71ca-8531-712ea73f581b`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

