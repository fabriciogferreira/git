### Evidência — 1º QA/CR pelo Fabrício

**Front** (`televisao-front` + `televisao-meet-front`)
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | falhou — front-e2e vermelho; meet-front-e2e sem stack em `:3001` |
| tsc | front ok; meet-front erro ambiente (`tsc` ausente no container bun) |
| lint | biome ok (front + meet-front) |
| contraste | n/a |
| feedback | n/a |
| comportamento | falhou — meet ainda renderiza só `<img>` (sem `<Media />` / ramo VIDEO); upload do exame no meet só aceita imagem; front principal ok no ramo VIDEO do exame |

**Back**
diff: `73dacd0..5225680` (vs `preview`, sem Pint isolado)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | falhou — change-set ainda aponta `Image.php` / `ImageService.php` removidos (`Path … does not exist`) |
| mutation | falhou — `needs_work` (Media cast L48–49 + 10 baselines red) |
| coverage | falhou — `needs_work` (Media/MediaService/EyeExamination + morphs) |
| all test | falhou — 10 failed / 1698 passed (SupportChat* + MorphOne supportChat); fronts biome ok |

**PRs:** api#121 · front#146 · meet-front#45 (OPEN)
