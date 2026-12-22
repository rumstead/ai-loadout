#!/usr/bin/env bash
set -uo pipefail

# Checks a drafted adversary review report against the limits in SKILL.md step 9.
# Prints one line per problem, or "ok".
#
#   bash check-report.sh <report file>

report="${1:?usage: check-report.sh <report file>}"
problems=0
say() { echo "$1"; problems=$((problems + 1)); }

section() { awk -v h="## $1" '$0 == h {on = 1; next} /^## / || /^Context:/ {on = 0} on' "$report"; }

if ! grep -Eq '^[0-9]+ findings?, [0-9]+ premise challenges?\. Reviewed by .+ via (copilot|opencode|subagent|inline), (other-model|same-model)' "$report"; then
  say "header line is not in the step 9 form: <n> findings, <m> premise challenges. Reviewed by <model> via <route>, <other-model | same-model: why>."
fi

words=$(wc -w < "$report")
if ((words > 550)); then
  say "$words words, over 550: move the last full finding to a line under ## Also, or cut Held and Not checked lines"
fi

full=$(section Findings | grep -Ec '^\*\*[0-9]+\.')
if ((full > 4)); then
  say "$full full findings, over 4: findings 5 on are one line each under ## Also"
fi

entries=$(section Premise | grep -c '^\*\*')
views=$(section Premise | grep -c "^Target's view: ")
if ((entries > 2)); then
  say "$entries premise entries, over 2"
fi
if ((entries != views)); then
  say "$entries premise entries but $views lines starting \"Target's view: \""
fi
if grep -Eiq "misses|(cannot|can't|does not|doesn't) meet|(did not|didn't|not) (check|verif)|unverified|could not (fetch|open|reach)" < <(section Premise); then
  say "a premise entry says it misses a constraint or was not verified: step 7 leaves that alternative out"
fi

if grep -Eq $'\xe2\x80\x93|\xe2\x80\x94' "$report"; then
  say "em or en dash found: use a comma, a colon, or two sentences"
fi

if ((problems == 0)); then
  echo ok
fi
exit $((problems > 0))
