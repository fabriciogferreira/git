<<<<<<< HEAD
# Coverage ledger

Personal stack for `~/git/televisao/prompts/coverage-testing.md`. One row per production file under `~/git/televisao/televisao-api/app` after **in-scope (diff) coverage** plus the progressive **file ratchet** on this VM. Not part of the Televisão test suite / CI.

Gates (see the prompt): always cover the change-set hunks; **new/small** files (≤80 executable lines) go to File raw `100%`; **large** files must raise File raw by **+1 percentage point** vs the previous row (capped at 100%).

While any changed `app/**/*.php` from the card’s `televisao-api` diff is missing here or fails those gates, the coverage stack still has work: use **`next coverage`** (one file) or **`correct coverages`** (drain all remaining); do not run `pre-qa.md` via `next prompt` on own-card while files remain. On colleague dispatcher, drain remaining files in that run.

Cross-chat skip: done row + matching `sha:<fp>` in Notes (`workvm-ledger-sha.sh`) — see `coverage-testing.md`. Missing `sha:` → re-measure once and stamp.

| File | Last measured | In-scope | Uncovered (in-scope) | File raw | Via test | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `app/Broadcasting/Payloads/PrescriptionSignatureChangedPayload.php` | `2026-11-17 11:01 -03` | `100%` | `—` | `100.0%` | `tests/Unit/Events/PrescriptionSignatureChangedTest.php` | `App\Broadcasting\Payloads\PrescriptionSignatureChangedPayload`; new file; File raw 100% |
| `app/Enums/SignatureStatusEnum.php` | `2026-11-17 11:01 -03` | `100%` | `—` | `100.0%` | `tests/Unit/Events/PrescriptionSignatureChangedTest.php` | `App\Enums\SignatureStatusEnum`; hunk `isTerminal()`; small-file 100% |
| `app/Enums/WebSocketEventType.php` | `2026-11-17 11:01 -03` | `100%` | `—` | `100.0%` | `tests/Unit/Events/PrescriptionSignatureChangedTest.php` | `App\Enums\WebSocketEventType`; hunk `PrescriptionSignatureChanged` case; small-file 100% |
| `app/Events/PrescriptionSignatureChanged.php` | `2026-11-17 11:01 -03` | `100%` | `—` | `100.0%` | `tests/Unit/Events/PrescriptionSignatureChangedTest.php` | `App\Events\PrescriptionSignatureChanged`; new file; File raw 100% |
| `app/Models/PrescriptionSignature.php` | `2026-11-17 11:01 -03` | `100%` | `—` | `100.0%` | `tests/Feature/Prescription/PrescriptionSignatureRealtimeTest.php`, `tests/Unit/Services/PrescriptionSignatureWebSocketRecipientResolverTest.php` | `App\Models\PrescriptionSignature`; hunk PHPDoc `|null` only — no executable in-scope lines; File raw 100% |
| `app/Services/AutentiqueWebhookService.php` | `2026-11-17 11:01 -03` | `100%` | `—` | `89.8%` | `tests/Feature/Prescription/PrescriptionSignatureRealtimeTest.php`, `tests/Feature/Prescription/AutentiqueWebhookTest.php` | `App\Services\AutentiqueWebhookService`; large; first ledger row (baseline raw 89.8%); closed L231-233 / L382-385 via race+recover tests; PCOV in sandbox |
| `app/Services/PrescriptionSignatureWebSocketRecipientResolver.php` | `2026-11-17 11:01 -03` | `100%` | `—` | `100.0%` | `tests/Unit/Services/PrescriptionSignatureWebSocketRecipientResolverTest.php` | `App\Services\PrescriptionSignatureWebSocketRecipientResolver`; new file; File raw 100% |
| `app/Http/Controllers/SupportChatController.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Feature/SupportChat` | `App\Http\Controllers\SupportChatController`; large; first row; in-scope `loadLastMessages` calls; `+1 legacy` L91 super mine null; `sha:d1dfe4c78a86`; PCOV host-card |
| `app/Http/Requests/SupportChat/SupportChatIndexRequest.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Unit/SupportChat/SupportChatScribeRequestParamsTest.php`, `tests/Feature/SupportChat/SupportChatIndexTest.php` | `App\Http\Requests\SupportChat\SupportChatIndexRequest`; small-file 100%; hunk `queryParameters`; `sha:8ec2c28afad7` |
| `app/Http/Requests/SupportChat/SupportChatMarkReadRequest.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Unit/SupportChat/SupportChatScribeRequestParamsTest.php`, `tests/Feature/SupportChat/SupportChatMarkReadTest.php` | `App\Http\Requests\SupportChat\SupportChatMarkReadRequest`; small-file 100%; hunk `bodyParameters`; `sha:937afa722a62` |
| `app/Http/Requests/SupportChat/SupportChatMessageIndexRequest.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Unit/SupportChat/SupportChatScribeRequestParamsTest.php` | `App\Http\Requests\SupportChat\SupportChatMessageIndexRequest`; small-file 100%; hunk `queryParameters`; `sha:4ffe29d3c82f` |
| `app/Http/Requests/SupportChat/SupportChatStoreMessageRequest.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Unit/SupportChat/SupportChatScribeRequestParamsTest.php`, `tests/Feature/SupportChat/SupportChatStoreMessageTest.php` | `App\Http\Requests\SupportChat\SupportChatStoreMessageRequest`; small-file 100%; hunk `bodyParameters`; `sha:e26be5acb3c5` |
| `app/Http/Requests/SupportChat/SupportChatUpdateMessageRequest.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Unit/SupportChat/SupportChatScribeRequestParamsTest.php`, `tests/Feature/SupportChat/SupportChatMessagesTest.php` | `App\Http\Requests\SupportChat\SupportChatUpdateMessageRequest`; small-file 100%; hunk `bodyParameters`; `sha:4b04e3183e0c` |
| `app/Http/Resources/SupportChat/SupportChatResource.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Unit/SupportChat/SupportChatModelAndResourceCoverageTest.php` | `App\Http\Resources\SupportChat\SupportChatResource`; small-file 100%; hunk `loadMissing`; removed dead `clinic === null` inside `whenLoaded`; `sha:3101ee6fec41` |
| `app/Models/SupportChat.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `100.0%` | `tests/Unit/SupportChat/SupportChatModelAndResourceCoverageTest.php` | `App\Models\SupportChat`; small-file 100%; hunks `lastMessage` + `latestMessage` early return; `sha:f57e6e0e2b57` |
| `app/Services/SupportChatService.php` | `2026-11-17 14:50 -03` | `100%` | `—` | `88.5%` | `tests/Unit/SupportChat/SupportChatLoadLastMessagesTest.php`, `tests/Feature/SupportChat` | `App\Services\SupportChatService`; large; first row (baseline raw 88.5%); in-scope `loadLastMessages` + `withTrashed` mark-read; `sha:a50b5cbfc21e`; PCOV host-card |
=======
# Coverage ledger (stub)

**Agent:** do **not** `@` / Read this file or the XDG table.

Pass rows: `~/.local/share/project-card-manager/ledgers/televisao/coverage-ledger.md`
— manager **Coverage** upsert only. Agent source: `latest.json`.
>>>>>>> experiment/host-cards-no-vm
