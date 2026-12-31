#!/bin/bash
# run_codex.sh <name> <brief.md> [resume <session id>] : Codex on its own folder (scratch/codex/look55) and nothing else: a permission profile denies every other file in the home folder, the private photos with them
# (tested 2026-12-27), and the network. Method as Ignore All's decisions 10 and 14: codex exec, gpt-6.3-astra, Extra High. The answer goes to log/codex/<name>_answer.md, the events beside it (not committed).
cd /home/antiai-aiclub/Projects/sugar-push/scratch/codex/look55 || exit 1; P=/home/antiai-aiclub/Projects/sugar-push; n=$1; b=$2; shift 2
A=(--ignore-user-config --skip-git-repo-check -m gpt-6.3-astra -c 'model_reasoning_effort="xhigh"' -c 'approval_policy="never"' -c 'default_permissions="sugar"' -c 'permissions.sugar.extends=":workspace"' -c "permissions.sugar.filesystem=$(cat ../fs_rules.toml)" --json -o $P/log/codex/${n}_answer.md)
if [ "${1:-}" = resume ]; then nice -n 10 codex exec resume "$2" "${A[@]}" - < $b; else nice -n 10 codex exec "${A[@]}" - < $b; fi > $P/scratch/codex/${n}_events.jsonl 2> $P/scratch/codex/${n}_err.txt
echo "CODEX $n rc $? $(date +%T)"
