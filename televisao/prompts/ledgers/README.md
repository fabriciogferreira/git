# Ledger tables (machine / outside git)

Problema: tabelas de pass em `prompts/` entravam no SCM e no contexto se alguém `@`-colasse.

Dados vivos (manager upsert only):

```
~/.local/share/project-card-manager/ledgers/televisao/
  mutation-ledger.md
  coverage-ledger.md
  pest-ledger.md
```

Bins: `workvm-host-card-mutation` / `workvm-host-card-coverage` / Tests (Pest).
Replay como primeira vez: `--ignore-ledger` ou `WORKVM_IGNORE_LEDGER=1` (não lê skip/ratchet; pass ainda faz upsert).
Agente: `latest.json` — nunca `@` / Read estes arquivos para planejar.
`equivalent` (Mutation):

```bash
workvm-host-card agent-host --project televisao --code <CODE> -- \
  ledger-upsert --project televisao --kind mutation --rows-file <path>
```

Stubs: `../mutation-ledger.md`, `../coverage-ledger.md`, `../pest-ledger.md`.
