# Coverage ledger (Opbed)

Personal stack for `~/git/opbed/prompts/coverage-testing.md`. One row per production file under `opbed-backend/app` after in-scope coverage on this VM.

Feature: job applications workflow on /job/applications  
sha:ab268f1a7ba7+ceec5984e0cd+2791474d1a24+ec1abca7cde7

| File | Last measured | In-scope | Uncovered (in-scope) | File raw | Via test | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `app/Http/Requests/User/UserUpdateRequest.php` | 2027-01-01 13:41 | 100.0% | none | 100.0% | `tests/Feature/User/UserUpdateTest.php`, `tests/Request/User/UserUpdateRequestTest.php` | Large-file ratchet met. sha:ab268f1a7ba7. |
| `app/Services/User/UserConfigForeignKeyService.php` | 2027-01-01 13:41 | 100.0% | none | 100.0% | skip_sha | sha:ceec5984e0cd. |
| `app/Services/User/UserConfigService.php` | 2027-01-01 13:41 | 100.0% | none | 100.0% | skip_sha | sha:2791474d1a24. |
| `app/Support/DemoUserConfig.php` | 2027-01-01 13:41 | 100.0% | none | 100.0% | skip_sha | sha:ec1abca7cde7. |
