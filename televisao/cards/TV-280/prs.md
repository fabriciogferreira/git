# PRs do card

_Dumped at 2026-12-17T20:24:20-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-api#125

- title: feat(TV-280): verificação facial na entrada e na chamada (api)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-280-face-verification-entry-and-call`
- url: https://github.com/TelevisaoHope/televisao-api/pull/125
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/48846530506/job/150200345172

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/48868133339/job/150276940850

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/48846530515/job/150200343961

### Reviews

- **HenriqueAngelo** · `COMMENTED` · 2026-12-11T17:03:00Z · review `6302905266`
- local: `aberto`

Bom trabalho na estrutura geral da feature — o controller ficou bem enxuto, a separação em `ConsultationFaceCheckService` + `ConsultationFaceEntryVerificationStore` + policy `sendFaceFrame` mantém o acoplamento baixo, a validação de MIME real no upload protege bem contra spoofing de extensão e as traduções estão sincronizadas entre `pt_BR` e `en`.

Deixei comentários pontuais nos arquivos com os pontos que valem ajuste antes do merge (principais: defaults em `config/face.php` + comportamento de `range(1, 0)`, log de `401`/`4xx` em produção com `APP_DEBUG=false`, e determinismo/flakiness em `ConsultationFaceCheckTest`), além de dois alinhamentos rápidos com o card TV-280 (PNG e limite de 2 MB vs 5 MB) e alguns ajustes de manutenção.

> **Nota fora do escopo deste PR (rastreamento do EMB-1 / TV-278):** quando o microserviço responde `422 invalid_embedding`, este PR já trata corretamente como `no_reference`, mas a regeração automática prevista no EMB-1 ainda não existe na `preview` — vale registrar como pendência separada para o médico não ficar travado até um `enroll` manual.
> Também vale rodar o `php-cs-fixer` e a suíte Pest completa para fechar os dois itens pendentes do checklist do PR.

- **felipeSoaresEnterScience** · `COMMENTED` · 2026-12-11T17:43:59Z · review `6303518156`
- local: `aberto`

- **felipeSoaresEnterScience** · `COMMENTED` · 2026-12-11T17:48:14Z · review `6303576114`
- local: `aberto`

- **HenriqueAngelo** · `APPROVED` · 2026-12-11T20:20:59Z · review `6305894147`
- local: `aberto`

OK

### Threads inline

#### thread `4891050239` · `config/face.php:23` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Sem valores default em `env()`, qualquer ambiente que subir sem alguma variável `FACE_*` no `.env` passa a receber `null`/`0` no runtime, com efeitos silenciosos difíceis de diagnosticar:

- `url` nula dispara `TypeError` em `PendingRequest::baseUrl(string $url)` na primeira chamada HTTP (HTTP 500 não capturado pelo service);
- `timeout` igual a `0` faz o Guzzle/cURL esperar **indefinidamente** (`CURLOPT_TIMEOUT_MS = 0`), prendendo o worker PHP;
- `connect_timeout` igual a `0` cai no fallback de 300 s da libcurl.

Manter defaults operacionais seguros para chaves não-secretas (deixando apenas `token` sem default, no mesmo padrão de `config/signature.php` e `config/mail.php`) evita quebra em deploys parciais.

```suggestion
    'url'             => env('FACE_MICROSERVICE_URL', 'http://face:28417'),
    'token'           => env('FACE_MICROSERVICE_TOKEN'),
    'timeout'         => (int) env('FACE_MICROSERVICE_TIMEOUT', 5),
    'connect_timeout' => (int) env('FACE_MICROSERVICE_CONNECT_TIMEOUT', 2),
```

#### thread `4891050272` · `config/face.php:60` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Mesmo ponto da seção anterior: sem fallback, variáveis ausentes no `.env` viram `0` via cast `(int)`:

- `entry_verification_ttl_minutes = 0`: `Cache\Repository::put()` interpreta TTL `<= 0` como remoção imediata, bloqueando a entrada do médico no `meeting-started`;
- `frame_max_kilobytes = 0`: a regra `max:0` rejeita qualquer upload real com 422;
- `frames_per_minute = 0`: `Limit::perMinute(0)` libera só 1 requisição por minuto e bloqueia as demais com 429;
- `max_concurrent_checks = 0`: dispara o comportamento inesperado de `range(1, 0)` no service (comentado lá).

```suggestion
  'check_interval_seconds'         => (int) env('FACE_CHECK_INTERVAL_SECONDS', 45),
  'entry_verification_ttl_minutes' => (int) env('FACE_ENTRY_VERIFICATION_TTL_MINUTES', 10),

  /*
    |--------------------------------------------------------------------------
    | Frame Upload
    |--------------------------------------------------------------------------
    |
    | `frame_max_kilobytes`: max size of a frame, same as PHP `upload_max_filesize`.
    | `frames_per_minute`: rate limit per user of the `face-checks` limiter.
    |
    */
  'frame_max_kilobytes'            => (int) env('FACE_FRAME_MAX_KILOBYTES', 2048),
  'frames_per_minute'              => (int) env('FACE_FRAMES_PER_MINUTE', 10),

  /*
    |--------------------------------------------------------------------------
    | Concurrency
    |--------------------------------------------------------------------------
    |
    | `max_concurrent_checks`: how many frames are compared at the same time.
    | Keep it below the number of PHP workers so the other requests are served.
    |
    */
  'max_concurrent_checks'          => (int) env('FACE_MAX_CONCURRENT_CHECKS', 1),
```

#### thread `4891050281` · `app/Services/ConsultationFaceCheckService.php:66` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Um detalhe traiçoeiro do PHP: `range(1, 0)` não retorna um array vazio — ele gera a sequência decrescente `[1, 0]`. Se `face.max_concurrent_checks` vier `0` por configuração ausente ou desativada, o loop acaba abrindo **duas** vagas (`face-check:slot:1` e `face-check:slot:0`) em vez de falhar fechado.

Além disso, se os timeouts vierem `0`, `$slotSeconds` vira `0` (no driver `database` o lock cai no fallback de 24 h; em `redis`/`array` fica sem TTL se o processo morrer no meio). Trocar por um `for` clássico e garantir `$slotSeconds >= 1` torna o comportamento previsível (`<= 0` significa nenhuma vaga → `UNAVAILABLE`):

```suggestion
    $slotSeconds = max(1, (int) config('face.microservice.timeout') + (int) config('face.microservice.connect_timeout'));
    $maxSlots = (int) config('face.max_concurrent_checks');

    for ($slot = 1; $slot <= $maxSlots; $slot++) {
```

#### thread `4891050291` · `app/Services/ConsultationFaceCheckService.php:108` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

`Debug::logError()` só grava quando `config('app.debug')` está `true` (`app/Utils/Debug.php`). Em produção (`APP_DEBUG=false`), erros de configuração como `401` (token divergente entre a API e o microserviço) ou erros de contrato `4xx` (`400`/`413`/`415`/`422 invalid_request`) ficam completamente silenciosos — o médico vê "verificação indisponível" e a operação não consegue diferenciar token errado de serviço fora do ar.

A própria documentação (`docs/reconhecimento-facial.md:265`) prevê alertar esse `401`. Como o contexto já está limpo (apenas `status` e `detail`, sem bytes da imagem, token ou embedding), vale usar `Log::error()` diretamente aqui (no mesmo padrão de `AutentiqueWebhookService`), mantendo o `catch (FaceServiceUnavailableException)` sem log como está.

*(Lembrar de trocar o import de `App\Utils\Debug` por `Illuminate\Support\Facades\Log`.)*

```suggestion
    Log::error('Face microservice verify request failed.', [
      'status' => $exception->response->status(),
      'detail' => $detail,
    ]);
```

#### thread `4891050300` · `app/Services/ConsultationMeetingLifecycleService.php:74` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Embora a `DB::transaction()` reverta o `UPDATE` de `personal_access_tokens` quando a `AuthorizationException` é lançada, manter a checagem de `isValid()` **depois** de `$accessToken->forceFill(...)->saveOrFail()` causa dois efeitos colaterais evitáveis a cada recusa do médico:

1. Executa um `UPDATE` + rollback desnecessário na tabela de tokens;
2. `saveOrFail()` chama `syncOriginal()`, deixando a instância `$accessToken` em memória com o `name` ativo, divergindo do estado revertido no banco caso algum chamador futuro capture a exceção.

Avaliar `$isAssignedDoctor` e validar `isValid()` antes do `saveOrFail()` (como estava antes do commit `1983c66`) deixa o fluxo mais limpo e evita escrita revertida:

```php
      $isClinicCollaborator = $this->isClinicCollaborator($lockedConsultation, $participant);
      $isAssignedDoctor = $participant->doctor !== null && $participant->doctor->id === $lockedConsultation->doctor_id;

      if ($isAssignedDoctor) {
        throw_unless(
          $this->faceEntryVerificationStore->isValid($lockedConsultation, $participant->doctor),
          new AuthorizationException(__('exception.face_check.entry_required')),
        );
      }

      $accessToken->forceFill([
        'name'         => $this->activeTokenName($lockedConsultation),
        'last_used_at' => now(),
      ])->saveOrFail();

      if ($isAssignedDoctor) {
        $lockedConsultation->doctor_left_at = null;
      }
```

#### thread `4891050310` · `app/Http/Requests/Consultation/ConsultationFaceCheckRequest.php:21`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Dois pontos rápidos relacionados a esta regra de validação:

1. **Alinhamento com o card TV-280:** aceitar apenas JPEG está totalmente coerente com `docs/reconhecimento-facial.md` e com o `televisao-meet-front` (que já gera `image/jpeg` via `canvas.toBlob`), mas o texto de **Privacidade** do card TV-280 ainda menciona *"aceita PNG, JPG e JPEG... PNG é convertido para JPEG antes de ir ao serviço"*. Vale alinhar a descrição do card para JPEG-only para evitar devolução no QA/validação (ou implementar a conversão em memória caso PNG seja realmente esperado).
2. **Tradução do atributo em `pt_BR`:** `lang/pt_BR/validation.php` ainda não define `'image' => 'imagem'` no array `attributes`, então erros de validação em português saem mistos (`"O campo image é obrigatório."`). Adicionar essa entrada resolve para todas as regras (`required`, `file`, `mimes`, `max`).

**felipeSoaresEnterScience** · 2026-12-11T17:43:59Z

Vou manter somente JPEG; aceitar PNG exigiria converter a imagem antes de enviar ao serviço. Com WebP era a mesma situação, e por isso o tirei do projeto. Assim sigo o modelo de reconhecimento, que só lê JPEG, e evito conversão.

#### thread `4891050321` · `.env.example:77`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Ponto de alinhamento entre ambiente, doc e card: o commit `1983c66` baixou o limite de `5120` (5 MB) para `2048` (2 MB) para refletir o `upload_max_filesize=2M` padrão do PHP na imagem Docker, mas tanto o card **TV-280** quanto o trecho adicionado em `docs/reconhecimento-facial.md:300` ainda descrevem a regra como **5 MB**.

Vale definir qual dos dois caminhos seguir para não ficar inconsistente:
- **Se a regra continuar 5 MB:** subir o `php.ini` da imagem (`upload_max_filesize=6M`, `post_max_size=8M`) junto com `FACE_FRAME_MAX_KILOBYTES=5120` (só mudar o `.env` sem o `php.ini` faz o PHP cortar em 2 MB antes do Laravel; e só mudar o `php.ini` deixando `2048` continua barrando em 2 MB);
- **Se 2 MB for o limite acordado:** atualizar o card TV-280 e a linha 300 da documentação.

**felipeSoaresEnterScience** · 2026-12-11T17:48:14Z

Vou manter somente 2 mb dos teste que fiz

quase nunca bate 1 mb

por causa e print da imagem da camera


vou atualizar a doc

#### thread `4891050330` · `app/Enums/FaceReasonEnum.php:74`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Para os motivos que `verify()` devolve hoje, a interpolação dinâmica funciona bem, mas o contrato do método fica aberto para 4 dos 12 cases do enum caso algum chamador futuro passe a usá-lo:

- `OK`, `MISSING` e `OVERRIDE` não têm entrada em `lang/*/exception.php`, então retornam a chave crua (`'exception.face_check.ok'`, etc.);
- `TOO_MANY_ATTEMPTS` precisa do parâmetro `:seconds`, então `->message()` devolve o placeholder literal (`"Aguarde :seconds segundos..."`);
- `MATCH` fica amarrado à cópia da chamada (`call_ok`), o que obriga `ConsultationFaceCheckController::entry()` a fazer um desvio separado para `entry_approved`.

Um `match ($this)` explícito (falhando cedo com `LogicException` para cases sem mensagem própria, ou separando o texto de sucesso de entrada vs chamada) evita esse vazamento silencioso de chave/placeholder no futuro:

```php
  public function message(): string
  {
    return match ($this) {
      self::MATCH => __('success.face_check.call_ok'),
      self::MISMATCH,
      self::NO_FACE,
      self::MULTIPLE_FACES,
      self::SPOOF,
      self::NO_REFERENCE,
      self::INVALID_IMAGE,
      self::UNAVAILABLE => __("exception.face_check.{$this->value}"),
      default           => throw new \LogicException("FaceReasonEnum::{$this->name} does not have a standalone message."),
    };
  }
```

#### thread `4891050342` · `app/Providers/AppServiceProvider.php:47` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:00Z

Nas rotas atuais isso funciona porque `throttle:face-checks` está dentro de `auth:sanctum` e a prioridade padrão do Laravel executa `Authenticate` antes de `ThrottleRequests`. Porém, como `user()` retorna `?User`, qualquer reuso futuro desse limiter nomeado fora de autenticação causaria um HTTP 500 ao acessar `->id` em `null`.

Receber `Request $request` e usar `$request->user()?->id ?: $request->ip()` segue o padrão da documentação do Laravel mantendo a chave por ID do usuário autenticado:

```suggestion
    RateLimiter::for('face-checks', fn (Request $request): Limit => Limit::perMinute(config('face.frames_per_minute'))
      ->by($request->user()?->id ?: $request->ip())
      ->response(fn (Request $request, array $headers): JsonResponse => response()->json([
```

#### thread `4891050363` · `tests/Feature/Consultation/ConsultationFaceCheckTest.php:32`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:01Z

Dois ajustes de robustez no `beforeEach`:

1. `RateLimiter::clear('face-checks')` aqui é inócuo: por padrão o `ThrottleRequests` gera a chave com hash (`md5('face-checks' . $userId)`), não a string literal `'face-checks'`. Os testes já ficam isolados porque `phpunit.xml` usa `CACHE_STORE=array`, que nasce vazio a cada teste.
2. Vale ativar `Http::preventStrayRequests()` e `configureFaceMicroserviceForTests()` (no mesmo padrão de `FaceRecognitionClientTest`). Sem isso, testes que não chamam `Http::fake()` (como `warns on a call frame without reference embedding` na linha 254, ou `rejects unsupported or oversized images` usando `Http::assertNothingSent()`) não bloqueariam uma chamada HTTP real em caso de regressão.

*(Se remover o `RateLimiter::clear`, lembrar de limpar o `use Illuminate\Support\Facades\RateLimiter;` no topo.)*

```suggestion
  Storage::fake('public');
  Storage::fake('local');
  configureFaceMicroserviceForTests();
  Http::preventStrayRequests();
```

#### thread `4891050386` · `tests/Feature/Consultation/ConsultationFaceCheckTest.php:54`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:01Z

Usar `config('face.microservice.url')` no padrão do `Http::fake()` desacopla o teste do host literal `face:28417` caso a URL de teste mude:

```suggestion
  $this->fakeVerify = function (array $body, int $status = Response::HTTP_OK): void {
    Http::fake([config('face.microservice.url') . '/verify' => Http::response($body, $status)]);
  };
```

#### thread `4891050399` · `tests/Feature/Consultation/ConsultationFaceCheckTest.php:146` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:01Z

Pequeno alinhamento com as convenções do repositório: `Http::failedConnection()` (já usado em `FaceRecognitionClientTest`) evita o FQCN inline da exceção, e `->assertServiceUnavailable()` segue a regra de assertions específicas do Pest (`.agents/rules/laravel-boost.mdc`, no mesmo estilo de `assertOk`/`assertUnprocessable` já usados no arquivo — vale o mesmo para a linha 320).

```suggestion
  if ($kind === 'connection') {
    Http::fake([config('face.microservice.url') . '/verify' => Http::failedConnection()]);
  } elseif ($kind === 'unauthorized') {
    ($this->fakeVerify)(['detail' => 'unauthorized'], Response::HTTP_UNAUTHORIZED);
  } else {
    ($this->fakeVerify)(['detail' => 'busy'], Response::HTTP_SERVICE_UNAVAILABLE);
  }

  ($this->sendFrame)('entry', ($this->meetingToken)($this->doctor->user))
    ->assertServiceUnavailable()
```

#### thread `4891050414` · `tests/Feature/Consultation/ConsultationFaceCheckTest.php:302` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:01Z

Este teste tem um risco clássico de flakiness no CI: o `RateLimiter` calcula `Retry-After` usando o relógio vivo (`Carbon::now()`), mas o teste dispara 10 requests em loop e compara a mensagem com `['seconds' => 60]` fixo (linha 306). Se o loop cruzar uma virada de segundo, o header cai para `59` e a asserção quebra de forma intermitente.

Congelar o relógio no início do teste com `$this->travelTo(now()->startOfSecond());` (como já é feito em `ConsultationExtendMeetingTest` e `ConsultationMeetingLifecycleEndpointTest`) garante determinismo — e já aproveito para sugerir `->assertTooManyRequests()`:

```suggestion
it('rate limits the frames per user', function () {
  $this->travelTo(now()->startOfSecond());
  ($this->fakeVerify)(($this->verdict)('match'));
  $token = ($this->meetingToken)($this->doctor->user);

  foreach (range(1, config('face.frames_per_minute')) as $ignored) {
    ($this->sendFrame)('call', $token)->assertOk();
  }

  ($this->sendFrame)('call', $token)
    ->assertTooManyRequests()
```

#### thread `4891050429` · `tests/Feature/Consultation/ConsultationFaceCheckTest.php:367`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:01Z

A cobertura de autorização e erros está bem estruturada; alguns cenários de borda ainda não exercitados que agregariam bastante proteção contra regressão:

- **Requisição sem token (`401`)** em `entry` e `call` (também garante o contrato de que `auth:sanctum` barra antes de `throttle:face-checks`);
- **Médico da consulta usando token Sanctum pessoal comum** → `403` sem chamar o microserviço (exercita `ensureValidMeetingAccess` quando a policy já autorizou o médico);
- **`SUPER_ADMIN` recusado** (garante que nenhum bypass global como o de `ConsultationPolicy::view()` vaze para `sendFaceFrame`);
- **Isolamento do cache entre consultas**: aprovar entrada na consulta A não pode liberar `meeting-started` na consulta B do mesmo médico;
- **`422` com `detail` desconhecido** (ex.: `invalid_request`) no `entry` → `503` com `reason: unavailable` sem gravar cache;
- No `ConsultationMeetingLifecycleServiceTest`, um caso verificando que `participantJoined()` sem verificação de entrada lança `AuthorizationException` e mantém o nome do token como `pending`.

#### thread `4891050434` · `docs/reconhecimento-facial.md:301` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:01Z

Nit de formatação: o `- ` inicial acabou saindo no commit `1983c66`, partindo a lista Markdown em duas.

```suggestion
- **Quem não está logado passa direto até a API.** O limite de frames por minuto é por usuário, então só começa a contar depois do login. Antes disso, qualquer um consegue ocupar a API com requisições que vão dar 401.
```

#### thread `4891050451` · `app/Integrations/FaceRecognition/Data/FaceVerificationResult.php:13`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T17:03:01Z

Nit: no commit `1983c66`, o encurtamento dos docblocks da integração acabou removendo duas informações de contrato que os tipos PHP sozinhos não expressam — aqui, em quais vereditos `distance` e `isReal` vêm nulos (`distance` só em `MATCH`/`MISMATCH`; `isReal` nulo quando anti-spoofing não rodou, em `NO_FACE` ou `MULTIPLE_FACES`), e em `FaceRecognitionClient`, a fronteira entre `FaceServiceUnavailableException` e `RequestException` (`401`/`422`). Vale manter essas duas frases de contrato para quem der manutenção futura.

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-meet-front#46

- title: feat(TV-280): verificação facial do médico na entrada da chamada (meet-front)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-280-face-verification-entry-and-call`
- url: https://github.com/TelevisaoHope/televisao-meet-front/pull/46
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **Biome Check** · workflow `Biome` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48859956065/job/150247864874

- **Build Project** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48859956033/job/150247865473

- **react-doctor** · workflow `React Doctor` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48859955938/job/150247864312

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48868066253/job/150276709097

- **React Doctor** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48859955938

### Reviews

- **HenriqueAngelo** · `COMMENTED` · 2026-12-11T16:53:29Z · review `6302762839`
- local: `aberto`

Boa separação entre a camada de mutation (`useVerifyFaceEntryConsultation`), orquestração (`useFaceEntryVerification`), utilitários de captura/recusa e os componentes do lobby — e ficou ótima a limpeza do código não utilizado da chamada periódica (TV-284) no último commit.

Deixei comentários pontuais nas linhas relevantes cobrindo alguns pontos de robustez de erro/ciclo de vida, acessibilidade e consistência com o restante do repositório.

**Ponto fora do diff (descrição do PR):**
Após o commit `4fffb40`, a seção *"Descrição da solução técnica"* deste PR ainda menciona elementos do commit anterior que já foram removidos ou alterados:
- os estados `idle`, `verifying`, `approved`, `refused` (atualmente o hook expõe `MutationStatus` do TanStack Query: `idle`, `pending`, `success`, `error`);
- a mutation `useVerifyFaceCallConsultation` e os schemas da verificação durante a chamada em `face-check.ts`.

Vale atualizar a descrição do PR para refletir o `HEAD` atual e manter o histórico alinhado para quem for revisar ou consultar depois.

- **HenriqueAngelo** · `APPROVED` · 2026-12-11T20:20:09Z · review `6305881391`
- local: `aberto`

OK

### Threads inline

#### thread `4890932329` · `src/schemas/face-check.ts:16`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:29Z

**Resiliência no parse de `reason` e strings vazias em `message`**

Hoje, se a API retornar `{ message: "...", reason: null }` ou qualquer novo valor do `FaceReasonEnum` fora dos 9 literais listados em `faceReasonSchema` (por exemplo `missing`, `override` ou um motivo futuro), o `safeParse` em `getFaceRefusal` falha por inteiro e descarta a `message` válida vinda da API — mesmo o `SpellError` já tendo parseado essa `message` via `apiResponseErrorSchema`.

Além disso, `z.string().nullable()` aceita `""` ou espaços em branco; como o `FaceCheckPanel` usa `??` (`props.faceCheck.message ?? ...`), uma string vazia impede o fallback e renderiza um `<p>` vazio dentro do alerta.

Em Zod 4, `.optional().catch(undefined)` garante que um `reason` `null` ou desconhecido vire `undefined` sem derrubar o restante do objeto, e o `.transform` normaliza strings em branco para `null`:

```suggestion
export const faceCheckEntryErrorSchema = z.object({
  message: z
    .string()
    .nullable()
    .optional()
    .transform((value) => value?.trim() || null),
  reason: faceReasonSchema.optional().catch(undefined),
});
```

#### thread `4890932367` · `src/utilities/face-refusal.ts:58`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:29Z

**Tratamento de timeout, erro de rede e fallback de `parsedError`**

Dois pontos que melhoram bastante a clareza do feedback para o médico quando algo falha fora de uma resposta HTTP estruturada:

1. **Timeout e erro de rede:** `AbortSignal.timeout(15_000)` rejeita com `DOMException` (`name === "TimeoutError"`) e falhas de rede/DNS do `fetch` rejeitam com `TypeError`. Como `getFaceRefusal` não trata esses casos, ambos caem em `{ reason: null, message: null }`, exibindo o título genérico *"Não foi possível confirmar sua identidade"* em vez de indicar indisponibilidade/timeout (o `FaceCheckPanel` já tem o título *"Verificação indisponível"* para `reason: "unavailable"`).
2. **Fallback para `error.getParsedError()`:** se um `SpellError` não bater em `faceCheckEntryErrorSchema`, ainda dá para aproveitar `error.getParsedError()` (que já usa `apiResponseErrorSchema`) antes de desistir da `message`.

Sugestão de ajuste (importando `faceReasonSchema` de `@/schemas/face-reason` e `FaceVideoNotReadyError` caso adicione a validação em `captureVideoFrame`):

```ts
export function getFaceRefusal(error: unknown): FaceRefusal {
  if (error instanceof FaceCameraOffError) {
    return { reason: faceLobbyReasonSchema.enum.camera_off, message: null };
  }

  if (error instanceof DOMException && error.name === "TimeoutError") {
    return {
      reason: faceReasonSchema.enum.unavailable,
      message: "A verificação demorou demais para responder. Tente novamente.",
    };
  }

  if (error instanceof TypeError) {
    return {
      reason: faceReasonSchema.enum.unavailable,
      message: "Não foi possível conectar ao servidor de verificação. Verifique sua internet e tente novamente.",
    };
  }

  if (error instanceof SpellError) {
    const refusal = faceCheckEntryErrorSchema.safeParse(error.unparsedData);

    if (refusal.success) {
      return { reason: refusal.data.reason ?? null, message: refusal.data.message };
    }

    const parsedError = error.getParsedError();
    if (parsedError && typeof parsedError === "object" && "message" in parsedError) {
      const message = typeof parsedError.message === "string" ? parsedError.message.trim() || null : null;
      return { reason: null, message };
    }
  }

  return {
    reason: null,
    message: error instanceof z.ZodError ? (error.issues[0]?.message ?? null) : null,
  };
}
```

#### thread `4890932375` · `src/utilities/capture-video-frame.ts:17` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:29Z

**Garantir que o `<video>` já tem um frame decodificado (`readyState`) antes de desenhar no canvas**

No ciclo do `HTMLVideoElement`, `videoWidth` e `videoHeight` já ficam maiores que `0` assim que os metadados carregam (`HTMLMediaElement.HAVE_METADATA`, `readyState === 1`), antes de o primeiro frame estar decodificado (`HAVE_CURRENT_DATA`, `readyState >= 2`).

Se o médico religar a câmera e clicar rapidamente em *"Tentar novamente"* nessa janela:
- com `readyState === 1`, `context.drawImage(video, ...)` não pinta nada no canvas e `toBlob(..., "image/jpeg")` codifica um JPEG totalmente preto — consumindo uma tentativa da API que tende a voltar como `no_face`;
- com `videoWidth === 0`, o `Error("Video has no dimensions")` genérico não é reconhecido por `getFaceRefusal`, exibindo o título genérico de falha de identidade.

Validar `readyState` junto às dimensões e lançar um erro tipado (ex.: `FaceVideoNotReadyError`, distinto de `FaceCameraOffError` porque a track pode já estar `live`) permite orientar o médico a aguardar a imagem aparecer sem desperdiçar requisição:

```ts
export class FaceVideoNotReadyError extends Error {
  constructor() {
    super("video_not_ready");
    this.name = "FaceVideoNotReadyError";
  }
}

// dentro de captureVideoFrame:
if (
  video.readyState < HTMLMediaElement.HAVE_CURRENT_DATA ||
  video.videoWidth === 0 ||
  video.videoHeight === 0
) {
  reject(new FaceVideoNotReadyError());
  return;
}
```

#### thread `4890932385` · `src/pages/public/meet/index.tsx:992`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:29Z

**Stale closure em `onApproved` durante a verificação assíncrona (+ guarda de consulta encerrada)**

1. **Stale closure de câmera/microfone:** `onApproved: () => joinCall(displayName)` fecha sobre a referência de `joinCall` do render em que o botão foi clicado. Como o `POST /face-checks/entry` pode levar até 15 s e os controles de câmera/microfone no `UserInfoForm` continuam clicáveis nesse intervalo, se o médico alternar microfone ou câmera enquanto aguarda a resposta, `joinCall` vai emitir `join_call` com os valores antigos de `enableVideoStream` e `enableAudioStream` (causando divergência entre o ícone de mudo/câmera e a track real transmitida).
2. **Guarda de consulta encerrada (nit):** se `handleMeetingClosed` rodar enquanto o `POST` ainda está em voo, `releaseCallResources` remove os listeners e desconecta o socket, mas mantém `connect.current === true`; checar `hasMeetingClosed.current` antes de chamar `joinCall` (e zerar `connect.current = false` em `releaseCallResources`) evita reanexar listeners e agendar `timeout_join` num socket já encerrado.

Como `useEffectEvent` já está importado neste arquivo (linha 6), dá para resolver o stale closure de forma limpa envolvendo o disparo do `joinCall`, e complementar desabilitando `toggle-preview-video-button` e `toggle-preview-audio-button` enquanto `faceCheck?.status === "pending"`:

```tsx
const handleApprovedFaceEntry = useEffectEvent((displayName: string) => {
  if (hasMeetingClosed.current) {
    return;
  }

  joinCall(displayName);
});

// em handleConnect:
if (meetingContext.current?.isDoctor) {
  faceEntryVerification.verifyDoctorFace(
    {
      consultationId: meetingContext.current.consultationId,
      video: localVideo.current,
      isCameraEnabled: enableVideoStream,
    },
    {
      onApproved: () => handleApprovedFaceEntry(displayName),
      onRefused: () => setIsStartMedia(true),
    },
  );
  return;
}
```

#### thread `4890932401` · `src/pages/public/meet/index.tsx:995`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:29Z

**Feedback de estado durante a verificação e efeitos colaterais antes da aprovação**

Dois pontos ligados ao que acontece antes deste `joinCall(displayName)`:

1. **Skeleton *"Conectando à sala..."* durante a verificação:** chamar `setIsStartMedia(false)` no início de `handleConnect` faz o `UserInfoForm` substituir o botão de entrada pelo skeleton *"Conectando à sala..."* enquanto o `FaceCheckPanel` já indica *"Verificando seu rosto..."* — mesmo com a sala já conectada (`isRoomConnected === true`). Separar esse estado no botão (ex.: manter o botão visível, `disabled`, com rótulo *"Verificando..."* quando `props.faceCheck?.status === "pending"`, e só acionar `setIsStartMedia(false)` ao entrar em `joinCall`) deixa o feedback bem mais coerente. *(Se o botão permanecer montado durante `pending`, vale também travar reentrância no `verifyDoctorFace` com um `ref` síncrono.)*
2. **Nit — `prepareLocalParticipant(displayName)` antes da aprovação:** hoje ele roda na linha 940 antes do `verifyDoctorFace`, adicionando tracks placeholder (`black()`/`silence()`) ao `localStream.current` e gravando em `participants.current` mesmo quando o rosto é recusado. Mover `prepareLocalParticipant(displayName)` para o início de `joinCall` mantém tentativas recusadas livres desse efeito colateral.

#### thread `4890932410` · `src/hooks/consultations/use-face-entry-verification.ts:53`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:29Z

**Expor `reset` para limpar recusa `camera_off` quando o médico religar a câmera**

Se o médico tentar entrar com a câmera desligada, a mutation entra em erro com `reason: "camera_off"`. Quando ele religa a câmera no preview, o overlay preto *"Câmera desligada"* desaparece, mas o `ErrorAlert` vermelho (*"Câmera desligada"*) e a borda vermelha do `FaceFramingGuide` permanecem na tela até o próximo clique em *"Tentar novamente"*, porque não há como limpar esse erro local.

Expor `reset: verifyFaceEntry.reset` aqui permite chamar `faceEntryVerification.reset()` no toggle da câmera quando ela voltar a ligar e `faceEntryVerification.reason === "camera_off"` (preservando os demais motivos de recusa até nova tentativa):

```suggestion
  return {
    status: verifyFaceEntry.status,
    reason: refusal.reason,
    message: refusal.message,
    verifyDoctorFace,
    reset: verifyFaceEntry.reset,
  };
}
```

*(Nit opcional: se quiser exportar o contrato completo do hook mantendo o padrão de `useDoctorWorkspacePreferences`, dá para adicionar `export type FaceEntryVerification = ReturnType<typeof useFaceEntryVerification>;` abaixo da função.)*

#### thread `4890932433` · `src/pages/public/meet/face-check-panel.tsx:32`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:29Z

**Nit — Reutilizar `LucideIcon` e alinhar ordem de imports**

Em outros componentes do repositório (`call-header.tsx`, `consultation-protocol.tsx`, `control-button.tsx`), ícones Lucide são tipados diretamente com `LucideIcon` de `"lucide-react"` em vez de um `ComponentType<...>` manual. Aproveitando o bloco, colocar `Schemas and types imports` antes de `Utils imports` também acompanha o padrão predominante no projeto (o mesmo vale para `use-face-entry-verification.ts`, `face-framing-guide.tsx` e `face-refusal.ts`):

```suggestion
//* Libraries imports
import {
  CheckCircle2Icon,
  GlassesIcon,
  Loader2Icon,
  MonitorOffIcon,
  ScanFaceIcon,
  SunIcon,
  UsersIcon,
  type LucideIcon,
} from "lucide-react";

//* Components imports
import { ErrorAlert } from "@/components/error-alert";

//* Schemas and types imports
import type { FaceEntryVerificationState } from "@/hooks/consultations/use-face-entry-verification";
import { faceLobbyReasonSchema } from "@/schemas/face-lobby-reason";
import { faceReasonSchema } from "@/schemas/face-reason";

//* Utils imports
import { cn } from "@/lib/utils";

type FaceCheckReason = NonNullable<FaceEntryVerificationState["reason"]>;

type GuidanceItemId = "light" | "centered" | "alone" | "accessories" | "live";

type GuidanceItem = {
  id: GuidanceItemId;
  text: string;
  icon: LucideIcon;
};
```

#### thread `4890932508` · `src/pages/public/meet/face-check-panel.tsx:57` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**Título de `invalid_image` está igual ao de `no_face`**

Na API (`FaceReasonEnum::INVALID_IMAGE`), `invalid_image` representa falha de leitura/decodificação da imagem (*"Não foi possível ler a imagem da câmera. Tente de novo."*), diferente de `no_face` (*"Nenhum rosto foi encontrado na câmera."*). Com o mapa atual, o alerta exibe o título *"Nenhum rosto encontrado"* acima de uma descrição que fala em falha de leitura da imagem.

Vale também revisar `HIGHLIGHTS_BY_REASON` na linha 48: destacar `["light", "centered"]` faz sentido para `no_face`, mas pode confundir em `invalid_image`.

```suggestion
  [faceReasonSchema.enum.no_face]: "Nenhum rosto encontrado",
  [faceReasonSchema.enum.invalid_image]: "Não foi possível ler a imagem",
```

#### thread `4890932517` · `src/pages/public/meet/face-check-panel.tsx:98` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**Padronizar seletor de teste para `data-test`**

O restante do repositório — inclusive o próprio `user-info-form.tsx` na mesma tela e os testes em `tests/meeting-deadline.test.tsx` — usa `data-test` (cerca de 30 ocorrências contra 0 `data-testid` anteriores). Padronizar aqui (e também na linha 114 em `#face-check-guidance`) mantém um contrato único de seletores:

```suggestion
      data-test="face-check-panel"
```

#### thread `4890932528` · `src/pages/public/meet/face-check-panel.tsx:137`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**Acessibilidade nos itens da lista (`aria-current` e `aria-label` em `<li>`) + convenção de layout e `data-test`**

Três ajustes pontuais neste bloco:

1. **`aria-current="true"`:** pela WAI-ARIA 1.2, `aria-current` indica um *único* item atual em um conjunto (como página ou etapa ativa), não destaque de erro/atenção — aqui, motivos como `no_face`, `mismatch` e `spoof` marcam 2 a 3 `<li>` simultaneamente. Se quiser expor o destaque fora da cor para leitores de tela, um `<span className="sr-only">Atenção: </span>` comunica o sentido correto.
2. **`aria-label` em `<li>`:** o papel implícito `listitem` tem *naming prohibited* em ARIA in HTML, além de repetir exatamente o texto visível do `<span>{item.text}</span>`.
3. **`data-test` e `translate-y-0.5`:** alinhar `data-testid` → `data-test` ao restante do repo e trocar `mt-0.5` por `translate-y-0.5` seguindo `.agents/rules/layout-style-conventions.mdc` (mesmo padrão usado em `src/components/ui/alert.tsx:7`).

```suggestion
            <li
              key={item.id}
              id={`face-check-guidance-${item.id}`}
              data-test={`face-check-guidance-${item.id}`}
              data-highlighted={isHighlighted || undefined}
              className={cn(
                "flex items-start gap-2 text-sm",
                isHighlighted ? "font-medium text-destructive" : "text-(--text-color2)",
              )}
            >
              <ItemIcon className="size-4 shrink-0 translate-y-0.5" aria-hidden={true} />
              <span>
                {isHighlighted && <span className="sr-only">Atenção: </span>}
                {item.text}
              </span>
            </li>
```

#### thread `4890932546` · `src/pages/public/meet/face-check-panel.tsx:156`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**`empty:hidden` na live region faz perder o anúncio de *"Verificando seu rosto..."***

Enquanto o status é `"idle"`, `#face-check-status` não renderiza filhos e `empty:hidden` aplica `display: none`, removendo o elemento da árvore de acessibilidade. Leitores de tela precisam que a live region (`role="status"`) já esteja exposta *antes* da inserção do texto; quando o estado muda de `"idle"` para `"pending"`, o container sai de `display: none` no mesmo commit em que o texto entra, então o anúncio inicial costuma ser ignorado.

Trocar para `empty:sr-only` (suportado no Tailwind v4) mantém a live region presente na árvore de acessibilidade enquanto vazia e fora do fluxo (`position: absolute`), evitando inclusive adicionar `gap-3` extra no `<section>`.

Aproveitando o mesmo bloco, incluí também `data-test`, `translate-y-0.5` (no lugar de `mt-0.5`) e `motion-safe:animate-spin` (alinhado ao `motion-safe:animate-pulse` do `FaceFramingGuide` para respeitar `prefers-reduced-motion`):

```suggestion
      <div
        id="face-check-status"
        data-test="face-check-status"
        aria-label="Estado da verificação facial"
        role="status"
        aria-live="polite"
        className="flex flex-col gap-2 empty:sr-only"
      >
        {props.faceCheck.status === "pending" && (
          <div className="flex items-start gap-2 text-sm">
            <Loader2Icon
              className="size-4 shrink-0 translate-y-0.5 motion-safe:animate-spin text-primary"
              aria-hidden={true}
            />
            <div className="flex flex-col">
```

#### thread `4890932564` · `src/components/error-alert.tsx:22`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**`aria-label` em `role="alert"` pode duplicar título ou ocultar a descrição (+ `data-test` e `role` redundante)**

- Definir `aria-label={props.title}` no container com `role="alert"` sobrescreve o nome acessível derivado dos filhos: dependendo do leitor de tela, isso anuncia o título duas vezes (label + `<Alert.Title>`) ou anuncia apenas o título ignorando `<Alert.Description>` — que justamente contém a mensagem de recusa da API.
- `Alert.Root` (`src/components/ui/alert.tsx:30`) já aplica `role="alert"` por padrão, então repetir aqui é desnecessário.
- Como `ErrorAlert` é um componente compartilhado em `src/components/`, usar `data-test={props.id}` (como em `ControlButton`) evita propagar `data-testid` fora da convenção do projeto.

```suggestion
    <Alert.Root
      id={props.id}
      data-test={props.id}
      variant="destructive"
      className={props.className}
    >
```

#### thread `4890932577` · `src/pages/public/meet/face-framing-guide.tsx:15` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**Padronizar seletor de teste para `data-test`**

Para manter consistência com `user-info-form.tsx` e os testes do repositório:

```suggestion
      data-test="face-framing-guide"
```

#### thread `4890932595` · `src/pages/public/meet/user-info-form.tsx:174` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**Nit — Evitar sobreposição do guia oval sobre o aviso *"Câmera desligada"***

Quando `props.enableVideoStream` é `false`, tanto o overlay `"Câmera desligada"` quanto o `<FaceFramingGuide>` usam `absolute inset-0`. Como o guia vem depois no DOM, a borda tracejada cruza o texto centralizado sem haver vídeo para enquadrar (e o `FaceCheckPanel` já comunica o estado de câmera desligada). Condicionar à câmera ligada deixa o preview mais limpo:

```suggestion
            {props.isDoctor && props.faceCheck && props.enableVideoStream && (
              <FaceFramingGuide status={props.faceCheck.status} />
            )}
```

#### thread `4890932606` · `src/hooks/consultations/mutations/use-verify-face-entry-consultation.ts:43`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-12-11T16:53:30Z

**Nit — `errorSchema` não é consumido por `Spellbinder.post`**

Em `src/lib/Spellbinder/request.ts` (linhas 162 e 180), `post` não desestrutura `errorSchema`: a validação de erro usa sempre `this.baseErrorSchema` (que em `formDataPrivateApi` já é o próprio `apiResponseErrorSchema`) e o campo extra acaba indo no `...rest` passado para `fetch`. Remover aqui evita a impressão de que o schema de erro está sendo sobrescrito por requisição:

```suggestion
    schema: faceCheckEntrySuccessSchema,
  });
```

### Comentários gerais

**github-actions[bot]** · 2026-12-09T11:56:33Z · comment `7550190959`

- local: `aberto`

<!-- react-doctor:summary -->

**React Doctor** found no new issues. 🎉

<sub>Reviewed by [React Doctor](https://react.doctor) for commit `ea23b0d`.</sub>
