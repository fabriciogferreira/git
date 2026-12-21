# Ledger tables (machine / outside git)

Problema: tabelas de pass (~50–70 KiB) em `prompts/` entravam no SCM e
no contexto se alguém `@`-colasse.

Dados vivos (manager upsert only):

```
~/.local/share/project-card-manager/ledgers/olie/
  mutation-ledger.md
  coverage-ledger.md
```

Bins: `workvm-host-card-mutation` / `workvm-host-card-coverage` (pass upsert).
Replay como primeira vez: `--ignore-ledger` ou `WORKVM_IGNORE_LEDGER=1` (não lê skip/ratchet; pass ainda faz upsert).
Agente: `latest.json` — nunca `@` / Read estes arquivos para planejar.
`equivalent` (Mutation): gravar rows num ficheiro do workspace e

```bash
workvm-host-card agent-host --project olie --code <CODE> -- \
  ledger-upsert --project olie --kind mutation --rows-file <path>
```

(`bin/workvm-host-card-ledger-upsert` no host via bridge — Shell sandboxed não escreve XDG.)
Stubs de prompt: `../mutation-ledger.md`, `../coverage-ledger.md`.
