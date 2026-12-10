# Gap seed — TV-289

- status: `ready`
- measured_at: 2026-12-10T13:37:47
- tip: `80ed3f099255dfb08394ea527ecd635184cd115a`
- api_main: `/home/fabricio/git/televisao/televisao-api`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/televisao/televisao-tv-289/worktree/git/televisao/cards/TV-289`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Enums/MediaTypeEnum.php`
- `app/Models/Clinic.php`
- `app/Models/ConsultationFaceDiscrepancy.php`
- `app/Models/Doctor.php`
- `app/Models/DoctorFaceEmbedding.php`
- `app/Models/EyeExamination.php`
- `app/Models/FinancialTransaction.php`
- `app/Models/Media.php`
- `app/Models/Store.php`
- `app/Models/User.php`
- `app/Observers/DoctorProfilePictureObserver.php`
- `app/Providers/AppServiceProvider.php`
- `app/Services/ClinicService.php`
- `app/Services/DoctorFaceEmbeddingService.php`
- `app/Services/DoctorService.php`
- `app/Services/EyeExaminationService.php`
- `app/Services/FinancialTransactionService.php`
- `app/Services/MediaService.php`
- `app/Services/StoreService.php`
- `app/Services/UserService.php`

## Tests (change-set)

### `tests/Feature/Clinic/ClinicIndexTest.php`
- **describe:** successes
- **it:** successfully lists clinics with default pagination and sorting
- **describe:** filters
- **it:** applies ascending sorting when direction is provided
- **it:** filters clinics by search term
- **it:** filters clinics by owner email
- **it:** filters clinics with completed registrations
- **it:** filters clinics with incomplete registrations
- **it:** applies pagination using page and limit query params
- **describe:** fails
- **it:** returns validation errors when query filters are invalid
- **describe:** permissions
- **it:** returns forbidden when the authenticated user cannot view clinics
- **it:** successfully lists clinics when the authenticated user is a SUPER_ADMIN

### `tests/Feature/Clinic/ClinicStoreTest.php`
- **describe:** successes
- **it:** successfully stores a new clinic
- **it:** reuses the existing user when the owner email already exists
- **it:** successfully creates a clinic without logo
- **describe:** fails
- **it:** returns validation errors when required fields are missing
- **describe:** permissions
- **it:** returns forbidden when the authenticated user cannot create clinics
- **it:** successfully creates a clinic when the authenticated user is a SUPER_ADMIN

### `tests/Feature/Clinic/ClinicUpdateTest.php`
- **describe:** successes
- **it:** successfully updates a clinic
- **describe:** fails
- **it:** returns the logo error message when the image is invalid
- **it:** returns validation errors if the provided data is invalid
- **describe:** permissions
- **it:** returns forbidden when the authenticated user cannot update clinics
- **it:** successfully updates a clinic when the authenticated user can update clinics

### `tests/Feature/Doctor/DoctorApprovalNotificationTest.php`
- **it:** sends a welcome email to the doctor after administrative approval
- **it:** submits the doctor welcome email through the existing microservice channel
- **it:** rolls back approval when the email microservice fails and permits a retry
- **it:** does not resend the email when the doctor is already approved
- **it:** rechecks approval inside the lock when called with an outdated doctor instance
- **it:** does not send approval emails for ineligible doctors
- **it:** does not send an approval email for unauthenticated requests
- **it:** does not let a doctor approve their own registration or send a welcome email

### `tests/Feature/Doctor/DoctorApproveTest.php`
- **it:** allows a doctor registered by a super to confirm the registration details
- **it:** does not allow a doctor to confirm the registration twice
- **it:** does not allow a doctor to confirm the registration of another doctor
- **it:** does not confirm a doctor without a profile picture
- **it:** does not let a super approve a self sign-up doctor without a profile picture
- **it:** does not allow a super to approve a doctor registered by a super

### `tests/Feature/Doctor/DoctorDeclinedInvitationTest.php`
- **describe:** super edits a doctor who declined the invitation
- **it:** sends the registration back to pending and keeps the last rejection
- **it:** sends the first access email again, even after a previous first access
- **it:** sends the email to the corrected address
- **it:** submits the email through the microservice channel
- **it:** rolls back the whole edit when the email microservice fails
- **it:** lets the doctor log in and decide again after the resend
- **it:** accepts the link of the new email to define the password and decline again
- **describe:** edits that do not resend the invitation
- **it:** does not send the email when a pending doctor is edited
- **it:** does not send the email when an approved doctor is edited
- **it:** keeps a self sign-up rejected by a super unchanged
- **it:** does not resend the invitation when someone who is not a super edits the doctor
- **describe:** super permanently deletes a doctor who declined the invitation
- **it:** removes the doctor, the user, the files, the tokens and the audit trail
- **it:** accepts the email as a query parameter and frees it for a new registration
- **it:** allows a super collaborator to delete
- **it:** requires the email of the doctor account
- **it:** explains that the email does not match the doctor account
- **it:** does not delete a doctor who has not declined the invitation
- **it:** does not allow profiles other than super to delete
- **it:** does not allow the doctor to delete the own declined invitation
- **it:** does not delete for unauthenticated requests
- **it:** returns not found when the doctor does not exist

### `tests/Feature/Doctor/DoctorRejectTest.php`
- **describe:** doctor registered by a super
- **it:** allows the doctor to decline the registration and retains the record
- **it:** does not allow a confirmed doctor to decline the registration
- **it:** does not allow a super to reject the registration
- **it:** requires a justification to decline the registration
- **describe:** self sign-up doctor
- **it:** allows a super to reject the registration
- **it:** does not allow the doctor to decline their own sign-up
- **it:** does not allow a super to reject an approved doctor
- **it:** does not reject a registration for unauthenticated requests
- **it:** returns not found when the doctor does not exist

### `tests/Feature/Doctor/DoctorRejectedSignUpTest.php`
- **describe:** rejection email
- **it:** sends the justification to the doctor when a super rejects a sign-up
- **it:** submits the rejection email through the microservice channel
- **it:** rolls back the rejection when the email microservice fails
- **it:** does not send the email when the doctor declines a registration made by a super
- **describe:** access of a rejected sign-up
- **it:** allows the doctor to log in and read their own data with the justification
- **it:** keeps blocking the login of a doctor who declined a registration made by a super
- **it:** blocks the rest of the system for a rejected sign-up
- **describe:** resubmit a rejected sign-up
- **it:** updates the data, keeps the last rejection and sends the sign-up back to review
- **it:** keeps the current files when none are sent
- **it:** lets a super decide the resubmitted sign-up again
- **it:** validates the corrected data
- **it:** does not allow a pending doctor to resubmit
- **it:** does not allow a super to use the route
- **describe:** permanently delete a rejected sign-up
- **it:** removes the doctor, the user, the files and the audit trail
- **it:** frees the email for a new sign-up
- **it:** requires the account email to confirm
- **it:** does not allow a pending doctor to delete the account this way
- **it:** does not allow an approved doctor to delete the account this way
- **it:** does not delete for unauthenticated requests

### `tests/Feature/Doctor/DoctorSignUpTest.php`
- **it:** signs up a doctor and stores the profile picture
- **it:** rejects sign-up without a profile picture and does not create the doctor
- **it:** rejects an empty profile picture and does not create the doctor
- **it:** rejects a profile picture outside the upload rules and does not create the doctor
- **it:** rejects sign-up at the service layer when enroll reports no face
- **it:** rejects a profile picture without a detectable face

### `tests/Feature/FaceDiscrepancy/ConsultationFaceDiscrepancyTest.php`
- **it:** resolves consultation, doctor and overriddenBy relations
- **it:** exposes discrepancyScreenshot morph scoped to discrepancy_screenshot relation
- **it:** links face discrepancies from consultation

### `tests/Feature/FaceEmbedding/DoctorApproveFaceEnrollTest.php`
- **it:** persists the face embedding during administrative approval
- **it:** persists the embedding when enroll succeeds
- **it:** does not persist an embedding when enroll reports no face
- **it:** restores a soft deleted embedding on re-enroll

### `tests/Feature/FaceEmbedding/DoctorFaceEmbeddingTest.php`
- **it:** casts embedding as encrypted array and stores ciphertext in the database
- **it:** rejects two current embeddings for the same doctor
- **it:** allows a new current embedding after the previous one is soft deleted
- **it:** scopes pendingProfilePicture separately from profilePicture
- **it:** force deletes all face embeddings when a doctor deletes their account

### `tests/Feature/FaceEmbedding/DoctorProfilePictureObserverTest.php`
- **it:** soft deletes the current face embedding when the doctor replaces the profile picture
- **it:** soft deletes the current face embedding when the profile picture is created
- **it:** keeps the current face embedding when the picture is not the profile picture
- **it:** keeps the current face embedding when the profile picture uri does not change
- **it:** ignores a profile picture that does not belong to a doctor

### `tests/Feature/FinancialTransaction/FinancialTransactionShowTest.php`
- **describe:** successes
- **it:** successfully shows a movement for the super
- **it:** shows the doctor as the owner of a doctor movement
- **it:** shows the consultation of a movement with patient, clinic and doctor
- **it:** shows the receipt of a payment
- **it:** shows the reversed transaction on a reversal and the reversal on the payment
- **it:** shows the main branch rates in force when the movement was created
- **it:** splits a payment value by the rates, with the rounding difference on the branch
- **it:** hides the value split from clinics and doctors
- **it:** shows the current main branch rates when they did not change after the movement
- **describe:** permissions
- **it:** returns forbidden when the authenticated user cannot view financial transactions
- **it:** successfully shows any movement when the authenticated user is a super
- **it:** shows a movement of its own clinic to clinic users
- **it:** returns forbidden when a clinic user views a movement of another clinic or of a doctor
- **it:** shows a movement of its own balance to the doctor
- **it:** hides the consultation total from the doctor
- **it:** hides the doctor and branch net values of the consultation from the clinic
- **it:** returns forbidden when a doctor views a movement of another doctor or of a clinic

### `tests/Feature/Store/StoreStoreTest.php`
- **it:** creates a store and its own administrator for either super role
- **it:** returns the address number as an integer when it is submitted as text
- **it:** reuses only an eligible store administrator without changing credentials
- **it:** rejects incompatible owner accounts
- **it:** rejects owners bound to active or deleted stores
- **it:** cleans uploads and rolls back new owner role and notification when image persistence fails
- **it:** validates required fields and protected attributes
- **it:** validates address and logo values
- **it:** rejects unsupported or oversized logos
- **it:** forbids creation by every other role
- **it:** rejects owners who also have another role

### `tests/Feature/User/UserStoreTest.php`
- **describe:** successes
- **it:** successfully creates a user
- **it:** successfully creates a doctor
- **it:** successfully creates a doctor with a PDF CRM document
- **describe:** as clinic admin
- **it:** creates a clinic collaborator with a collaborator on the authenticated clinic
- **it:** creates a clinic admin with a collaborator on the authenticated clinic
- **describe:** fails
- **it:** rejects a CRM document that is neither a PDF nor an image
- **it:** requires CRM data when creating a doctor
- **it:** rejects invalid CRM data when creating a doctor
- **it:** rejects a non-positive CRM number when creating a doctor
- **it:** fails because validation
- **it:** preserves committed user creation when the first access notification fails

### `tests/Feature/User/UserUpdateTest.php`
- **describe:** successes
- **it:** successfully updates the user
- **it:** successfully updates the doctor CRM data
- **it:** successfully replaces the doctor CRM document with a PDF
- **describe:** fails
- **it:** rejects an invalid CRM number when updating a doctor
- **it:** fails because validation
- **it:** fails because the super admin role cannot be changed
- **it:** fails because the doctor role cannot be changed
- **describe:** password change notification
- **it:** successfully updates the password
- **it:** does not update the password when it is not sent
- **it:** does not update the password when it is the same as the current password
- **it:** fails because the super admin role cannot be changed
- **it:** should rollback the user update when the password change notification fails

### `tests/Unit/Services/MediaServiceTest.php`
- **it:** soft deletes the media when its file is removed
- **it:** stores a video file as VIDEO media
- **it:** stores an image file as IMAGE media
- **it:** replaces an image with a video keeping the same media record
- **it:** returns null and stores nothing when there is no file and no current media
- **it:** casts the factory video state to the VIDEO type

## Notebook titles

- Caderno — index
- notebook_id: `01a237c4-1de9-73db-9128-a9329048ced2`
- default_page_id: `11959`
- pages: **1**
- [Página principal](./11959-p-gina-principal.md) (`11959`)

## project.md excerpt

```markdown
# TV-289 — Classe `Image` - Refatorar para `Media`

_Dumped at 2026-12-10T13:32:00-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a237c4-1ccc-7043-9455-5d618df9b006`
- code: `TV-289`
- parent_id: `None`
- funnel: `728` Dev - Tele.Visão

## Description

[REFACTOR] Card referente a uma `refatoração` do projeto.

Exemplo para título:
- PaymentService - Remover duplicação de código.
- Geral - Trocar Bootstrap por TailwindCSS

## Current funnel step

- `4151` QA/CR (catalog: **QA/CR**)

## Docs form (Finalize)

_No docs form on Dev - Tele.Visão (Finalize does not require pre-qa-docs.json)._
```

