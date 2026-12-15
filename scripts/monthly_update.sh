#!/usr/bin/env bash
# Monthly Conference Census update (pylon cron, 15th 07:30):
#   30 7 15 * *  $HOME/conference-census/scripts/monthly_update.sh >> $HOME/conference-census/logs/update.log 2>&1
# A headless Claude Code run checks the CSVs against official sites (scripts/monthly_prompt.md);
# this script then validates, commits and pushes. Uses whichever Claude account is logged in on
# this Linux account, and the repo deploy key (ssh alias github-conference-census) for the push.
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$HOME/venvs/work/bin:/usr/local/bin:/usr/bin:/bin"
PY="$HOME/venvs/work/bin/python"
mkdir -p logs
status() { printf '{"date":"%s","status":"%s","note":"%s"}\n' "$(date +%F)" "$1" "$2" > logs/last_run.json; }

echo "=== $(date '+%F %T') ==="
git pull --rebase --quiet origin main || { echo "git pull failed"; status fail "git pull failed"; exit 1; }
rm -f logs/changes.txt

timeout 3600 claude -p "$(cat scripts/monthly_prompt.md)" \
  --model sonnet \
  --permission-mode acceptEdits \
  --allowedTools "WebSearch" "WebFetch" "Agent" "Read" "Edit" "Write" "Glob" "Grep" \
     "Bash($PY scripts/build_data.py)" "Bash(~/venvs/work/bin/python scripts/build_data.py)" \
  --disallowedTools "Bash(git:*)" \
  > logs/claude_last.txt 2>&1
rc=$?
echo "claude exit $rc"
tail -20 logs/claude_last.txt

# only data files may change
other=$(git status --porcelain | awk '{print $2}' | grep -v -E '^(data/|scripts/build_data.py$|logs/)' || true)
if [ -n "$other" ]; then
  echo "unexpected changes, reverting: $other"
  git checkout -- $other 2>/dev/null; git clean -fdq -- $other 2>/dev/null
fi

if ! "$PY" scripts/build_data.py; then
  echo "build failed, reverting data"; git checkout -- data scripts/build_data.py
  status fail "build_data.py failed after the Claude run (exit $rc)"; exit 1
fi

git add data scripts/build_data.py
msg="data: monthly check $(date +%F)"
[ -s logs/changes.txt ] && msg="$msg

$(head -40 logs/changes.txt)"
if git diff --cached --quiet; then
  echo "nothing to commit"
else
  git -c user.name="mjseo" -c user.email="mjseo@uos.ac.kr" commit -qm "$msg" || { status fail "commit failed"; exit 1; }
  timeout 120 git push -q origin main || { status fail "git push failed"; exit 1; }
fi
n=$(grep -cv "^no changes$" logs/changes.txt 2>/dev/null || true); n=${n:-0}
[ "$rc" -eq 0 ] && status ok "$n rows changed" || status fail "claude exit $rc ($n rows changed, pushed what validated)"
echo "done: $(cat logs/last_run.json)"
