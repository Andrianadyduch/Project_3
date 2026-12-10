#!/usr/bin/env bash
set -euo pipefail

non_interactive=false
if [[ ${1:-} == --exec ]]; then
    non_interactive=true
    shift
fi

if [[ $# -ne 2 || -z ${2:-} ]]; then
    printf 'Використання: bash scripts/run-qa-agent.sh [--exec] {qa-reviewer|test-implementer} "завдання"\n' >&2
    exit 2
fi

role=$1
task=$2
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"

case "$role" in
    qa-reviewer)
        policy=(--sandbox read-only --disable apps --disable plugins --disable request_permissions_tool)
        ;;
    test-implementer)
        policy=(--sandbox workspace-write -c sandbox_workspace_write.network_access=true)
        ;;
    *)
        printf 'Невідомий субагент: %s\n' "$role" >&2
        exit 2
        ;;
esac

prompt="Делегуй завдання іменованому субагенту Codex із типом $role. Дочекайся його результату й поверни його висновки. Якщо ця роль недоступна, повідом про це і зупинися.
Завдання: $task"
if "$non_interactive"; then
    exec codex exec --cd "$repo_root" --strict-config -c 'approval_policy="never"' \
        --enable multi_agent_v2 "${policy[@]}" --json "$prompt"
fi
exec codex --cd "$repo_root" --no-daemon --strict-config --ask-for-approval never \
    --enable multi_agent_v2 "${policy[@]}" "$prompt"
