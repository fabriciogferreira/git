# olie-e2e

Playwright E2E against management. Lives in this meta-repo, not in the company remote, so a card can be checked in the browser without a manual pass.

## Run (preferred — one stack)

```bash
cd .. && docker compose up -d
# olie-e2e stays up with the rest of the stack

# run tests (both projects: shared-seed storageState + auth-driven):
docker compose exec e2e npx playwright test --project=chromium --project=chromium-auth
# or from this repo:
./run.sh
./run.sh tests/auth.smoke.spec.ts
```

Auth coverage in `tests/auth.smoke.spec.ts`:

- Management login success toast, empty-field validation, invalid credentials toast,
  create-account / forgot-password links, and logout back to `/auth`
- Landing get-started invalid login toast, register validation, successful signup →
  confirm-email, and duplicate-email API feedback

Dockerfile mirror in the company clone: `~/git/olie/docker-workspace/e2e/Dockerfile`
(keep in sync with this repo’s `Dockerfile`). The service that actually runs is
`../docker-compose.yml` in this meta-repo.

## Standalone (optional)

```bash
# stack already up on docker-workspace_olie-network
docker compose up -d
./run.sh
```

Defaults: `tester@olie.ai` / `password` (api-main seed). Specs create their own project via `quick-store`.

## Parallel / auth reuse

Host-card default is **`E2E_WORKERS=16`** (API via nginx+php-fpm+OPcache). Shared-seed specs use a **setup** project that
writes `test-results/.auth/user.json` (storageState); most tests then skip re-login.
Isolated-company specs use `tests/fixtures/isolated.ts` (one provision + login per worker).

```bash
docker compose exec e2e npx playwright test --project=chromium --workers=3 \
  tests/features/step-forms-before-create.spec.ts
```

Auth-driven / stub-login specs run under `--project=chromium-auth` (no storageState).

Full shared-seed suite when unstable:

```bash
E2E_WORKERS=1 docker compose exec e2e npx playwright test --project=chromium --project=chromium-auth
```

Manager Tests gate: default is the **full** suite. Short pack: `E2E_SUITE=smoke`.

## reCAPTCHA (local)

E2E stubs `grecaptcha` in the browser. `APP_ENV=local` still calls Google, so
use Google's public **test key pair** via env only: `RECAPTCHA_SECRET` in
`api-main` `.env`, and when browser login must avoid Google challenges,
`VITE_APP_RECAPTCHA_SITE_KEY` in `packages/management/.env.development.local`.
Canonical steps: `~/git/olie/prompts/workflow-policy/host.md` ("Temporary E2E
CAPTCHA"). Do not stub the management API. Do not comment out or delete
`RecaptchaValidate` / front `getToken()` code.

## Feature specs — sem CODE no nome

Arquivos em `tests/features/` são da **suite do projeto**, não da branch do card.
Nome descritivo só (`content-scroll-to-bottom.spec.ts`), **sem** `dop-1168-` /
`os-570-`. Finalize→Concluído e o purge do login tiram o prefixo se ainda existir
(`lib/host_card_e2e_strip_code.py`). `test.describe` / dados de seed podem citar
o CODE; o **filename** não.

## Feature gates (auto-skip)

Specs under `tests/features/` (and OS-505 logs-hide cases) call `requireFeature` /
`requireLogsFilterHidesMessage`. Missing UI on the running front → **skip**, not fail.

Optional overrides: copy `.env.example` → `.env`.
