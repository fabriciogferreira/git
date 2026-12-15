### Evidência — 2º Correção

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (sem mudança no olie-fronts) |
| e2e | verificado localmente (ok) — suite privada + baseline da tela de configuração |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a (toast `validation_errors` já existente) |
| comportamento | n/a (produto management inalterado; asserts alinhados ao contrato REST) |

**Back**
diff: 5affcf3c..ebd241b7 (+ worktree sujo até o Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (tooling ausente → Typecheck empty) |
| mutation | 100% no recorte ExecuteAlign; meta 1 pp: n/a |
| coverage | pass no change-set (in-scope coberto); meta 1 pp: n/a |
| all test | 15954 passed / 10 skipped (api-main); e2e 205 passed + unit 6 passed |

Review `6351019880` (GuiHSilva): `persist*` compartilha núcleos com `execute()` (em uso, unicidade/`validation_errors`, `assertUsable`, same-funnel); Feature + suite privada atualizados; Gap ready / Coverage pass / Mutation pass / Tests pass / Typecheck empty.
