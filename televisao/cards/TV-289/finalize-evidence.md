### Evidência — 2º QA/CR pelo Fabrício

**Front** (`televisao-front` + `televisao-meet-front`)
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) |
| tsc | front ok; meet-front ok no change-set (13 erros fora do change-set) |
| lint | biome ok (front + meet-front) |
| contraste | n/a |
| feedback | n/a |
| comportamento | falhou — envio de vídeo do exame ainda recusado nos dois fronts; prévia do formulário no front principal ainda usa Image |

**Back**
diff: `73dacd0..80ed3f0` (vs `preview`, sem Pint isolado)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | falhou — a análise recebeu `app/Models/Image.php` e `app/Services/ImageService.php`, que não existem mais (`Path /srv/app/Models/Image.php does not exist`) |
| mutation | falhou — `needs_work` (cast de `Media.type` L51–52; `MediaService` L52 e L61; `EyeExamination` L99 e L108; `DoctorFaceEmbeddingService` L54 e L56) |
| coverage | falhou — `needs_work` (Clinic, Doctor, DoctorFaceEmbedding, EyeExamination, FinancialTransaction, Store, User, DoctorFaceEmbeddingService, UserService; sem teste relacionado em AppServiceProvider, ClinicService, EyeExaminationService, FinancialTransactionService e StoreService) |
| all test | falhou — 10 failed / 1738 passed (SupportChat*; `Clinic::supportChat()` já é BelongsTo em preview). Fronts biome ok |

**PRs:** api#121 · front#146 · meet-front#45 (OPEN)
