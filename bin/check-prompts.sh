#!/usr/bin/env bash
# Valida contratos mecânicos dos prompts versionados.
# Evita placeholder vazio, caminho aposentado ou referência de ciclo de vida
# divergente; não consulta MCP nem altera card, repositório ou ambiente.
set -euo pipefail

BIN_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$BIN_DIR/.." && pwd)"
# Project prompts live next to the product tree (olie/, locav/, vid2agent-code/, …).
OLIE_DIR="$REPO_ROOT/olie/prompts"
LOCAV_DIR="$REPO_ROOT/locav/prompts"
TELEVISAO_DIR="$REPO_ROOT/televisao/prompts"
VID2_DIR="$REPO_ROOT/vid2agent-code/prompts"

check_card_project_prompts() {
    local dir="$1"
    local label="$2"
    local handoff="$3"
    local required_card_prompts=(
        implementation.md
        correction.md
        recommendation.md
        "$handoff"
        colleague-review.md
        production-review.md
    )

    for prompt in "${required_card_prompts[@]}"; do
        if ! rg -F '{{ code }}' "$dir/$prompt" >/dev/null; then
            echo "error: $label/$prompt não tem o placeholder {{ code }}" >&2
            exit 1
        fi
    done

    # Ignore policy prose that mentions mustache examples; still ban real alt placeholders in paste prompts.
    if rg -n -P '\{\{(?! code \}\})' "$dir" --glob '!workflow-policy.md' --glob '!**/workflow-policy/**' >/dev/null; then
        echo "error: placeholder $label fora do formato {{ code }}" >&2
        rg -n -P '\{\{(?! code \}\})' "$dir" --glob '!workflow-policy.md' --glob '!**/workflow-policy/**' >&2 || true
        exit 1
    fi

    for prompt in workflow.md correction.md; do
        if ! rg -F 'workflow-policy.md' "$dir/$prompt" >/dev/null; then
            echo "error: $label/$prompt deve usar workflow-policy.md" >&2
            exit 1
        fi

        if ! rg -F 'changes-requested' "$dir/$prompt" >/dev/null ||
            ! rg -F 'in-progress' "$dir/$prompt" >/dev/null; then
            echo "error: $label/$prompt deve usar os estágios lógicos compartilhados" >&2
            exit 1
        fi
    done

    # Olie: section lives in workflow-policy/tools.md after the split; Locav keeps monolith.
    if ! rg -F 'Tooling failures and stalls' "$dir/workflow-policy.md" >/dev/null &&
        ! rg -F 'Tooling failures and stalls' "$dir/workflow-policy/tools.md" >/dev/null 2>/dev/null; then
        echo "error: $label precisa de 'Tooling failures and stalls' em workflow-policy.md ou workflow-policy/tools.md" >&2
        exit 1
    fi

    local paste_ready=(
        "${required_card_prompts[@]}"
        validation.md
        implementation-validation.md
        workflow.md
        project.md
    )
    if [ ! -f "$dir/implementation-validation.md" ]; then
        echo "error: $label falta implementation-validation.md (validação só de código antes do handoff)" >&2
        exit 1
    fi
    if ! rg -F 'implementation-validation.md' "$dir/$handoff" >/dev/null ||
        ! rg -F 'implementation-validation.md' "$dir/workflow.md" >/dev/null; then
        echo "error: $label $handoff e workflow.md devem referenciar implementation-validation.md" >&2
        exit 1
    fi
    for prompt in "${paste_ready[@]}"; do
        if ! rg -F 'this prompt needs updating' "$dir/$prompt" >/dev/null &&
            ! rg -F 'this prompt may need updating' "$dir/$prompt" >/dev/null; then
            echo "error: $label/$prompt (colar sozinho) precisa de 'this prompt needs updating' (ou 'may need')" >&2
            exit 1
        fi
    done
    # Ban relative *prompt* paths without ~/git/ or workflow-policy/.
    # Ignore dump/artifact paths (notebook/, cards/, lib/, latest.json) — those are not prompt refs.
    # Module tree is checked only via the index + tooling-failures contract above.
    if rg -n '`[^`]+/[^`]+\.md`' "$dir" \
        --glob '!README.md' \
        --glob '!workflow-policy.md' \
        --glob '!workflow-policy/*.md' \
        --glob '!ledgers/**' |
        rg -v '`~/git/' |
        rg -v '`~/.local/share/' |
        rg -v '\$\{XDG_DATA_HOME' |
        rg -v '`workflow-policy/' |
        rg -v 'notebook/' |
        rg -v 'olie/cards/' |
        rg -v 'locav/cards/' |
        rg -v 'televisao/cards/' |
        rg -v 'lib/' |
        rg -v 'bin/' |
        rg -v 'app/' |
        rg -v '^\S+:[0-9]+:.*(pt-br|en)\.json' >/dev/null; then
        echo "error: prompt $label referencia path *.md sem ~/git/ (use absoluto ou workflow-policy/):" >&2
        rg -n '`[^`]+/[^`]+\.md`' "$dir" \
            --glob '!README.md' \
            --glob '!workflow-policy.md' \
            --glob '!workflow-policy/*.md' \
            --glob '!ledgers/**' |
            rg -v '`~/git/' |
            rg -v '`~/.local/share/' |
            rg -v '\$\{XDG_DATA_HOME' |
            rg -v '`workflow-policy/' |
            rg -v 'notebook/' |
            rg -v 'olie/cards/' |
            rg -v 'locav/cards/' |
            rg -v 'televisao/cards/' |
            rg -v 'lib/' |
            rg -v 'bin/' |
            rg -v 'app/' >&2 || true
        exit 1
    fi
    if rg -n 'Do not repeat `' "$dir" --glob '!README.md' >/dev/null; then
        echo "error: nota de manutenção 'Do not repeat' em prompt paste-ready ($label)" >&2
        rg -n 'Do not repeat `' "$dir" --glob '!README.md' >&2 || true
        exit 1
    fi
}

check_card_project_prompts "$OLIE_DIR" "olie/prompts" "finalize.md"
check_card_project_prompts "$LOCAV_DIR" "locav/prompts" "pre-qa.md"
check_card_project_prompts "$TELEVISAO_DIR" "televisao/prompts" "pre-qa.md"

for dir in "$OLIE_DIR" "$LOCAV_DIR" "$TELEVISAO_DIR" "$VID2_DIR"; do
    # Retired meta layout used `files/` overlays; do not ban prose about olie-ai/docs.
    if [ -d "$dir" ] && rg -n 'files/' "$dir" --glob '!workflow-policy/**' >/dev/null; then
        echo "error: prompt em $dir contém caminho aposentado (files/)" >&2
        rg -n 'files/' "$dir" --glob '!workflow-policy/**' >&2 || true
        exit 1
    fi
    # API field name funnel_step_id is fine with a variable; hard-coded numeric ids are not.
    if [ -d "$dir" ] && rg -n 'funnel_step_id["[:space:]]*[:=]["[:space:]]*[0-9]' "$dir" >/dev/null; then
        echo "error: prompt em $dir hard-coda funnel_step_id numérico — use o id vivo do MCP" >&2
        rg -n 'funnel_step_id["[:space:]]*[:=]["[:space:]]*[0-9]' "$dir" >&2 || true
        exit 1
    fi
done

for f in "$VID2_DIR"/guest-api-ready-for-olie.md "$VID2_DIR"/host-ollama-ready.md; do
    if [ -f "$f" ] && ! rg -i 'prompt.*(atualizado|melhorar)|prompt needs' "$f" >/dev/null; then
        echo "error: $(basename "$f") deve avisar para parar e melhorar o prompt se tooling falhar" >&2
        exit 1
    fi
done

echo "prompt check ok (6 card prompts × olie+locav+televisao)"
