### Evidência — 1º QA/CR pelo Fabrício

**Front** (`televisao-front` + `televisao-meet-front`)
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a |
| comportamento | falhou — meet ainda renderiza só `<img>` (sem `<Media />` / ramo VIDEO); upload do exame no meet só aceita imagem; front principal ok no ramo VIDEO do exame |

**Back**
diff: `73dacd0..5225680` (vs `preview`, sem Pint isolado)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | n/a |
| mutation | pending (user) — artefato manager ausente |
| coverage | pending (user) — artefato manager ausente |
| all test | n/a (não medido nesta review) |

**PRs:** api#121 · front#146 · meet-front#45 (OPEN; meet/api `UNSTABLE`)
