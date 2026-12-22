#!/usr/bin/env bash
set -euo pipefail

# Runs skills/adversary-review/scripts/resolve-target.sh against a throwaway
# repository, with a stub gh on PATH.

script="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/skills/adversary-review/scripts/resolve-target.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
failed=0

check() {
  if "${@:2}"; then
    echo "ok   $1"
  else
    echo "FAIL $1"
    failed=1
  fi
}
value() { sed -n "s/^$1: //p" "$tmp/out"; }
run() { bash "$script" "$@" > "$tmp/out" 2> "$tmp/err"; }

export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com
commit() { # commit <file> in the current directory
  echo "$1" > "$1"
  git add "$1"
  git commit -q -m "add $1"
}

# origin is acme/widgets with main, a release branch one commit ahead of it,
# and PR 7 into release.
git init -q --bare -b main "$tmp/acme/widgets.git"
git clone -q "$tmp/acme/widgets.git" "$tmp/repo" 2> /dev/null
cd "$tmp/repo"
commit on-main.txt
git push -q origin main
git remote set-head origin main
git checkout -q -b release
commit on-release.txt
git push -q origin release
git checkout -q -b pr-head
commit in-pr.txt
git push -q origin pr-head:refs/pull/7/head
git checkout -q main
git branch -q -D pr-head release
git checkout -q -b feature/one
commit on-feature.txt
git checkout -q main

mkdir "$tmp/bin"
cat > "$tmp/bin/gh" << 'STUB'
#!/usr/bin/env bash
case "$1 $2" in
  "auth status") exit "${GH_STUB_AUTH:-0}" ;;
  "pr view") printf '%s\n' "https://github.com/acme/widgets/pull/7" release "# add in-pr" "" "the body" ;;
  *) exit 1 ;;
esac
STUB
chmod +x "$tmp/bin/gh"
PATH="$tmp/bin:$PATH"

run pr 7 "$tmp/s1"
check "pr: the worktree holds the PR head" test -f "$(value worktree)/in-pr.txt"
check "pr: the diff holds the PR's file" grep -q in-pr.txt "$(value diff)"
check "pr: the diff is against the PR's base, not the default branch" \
  bash -c "! grep -q on-release.txt '$(value diff)'"
check "pr: the description holds the title and body" grep -q "the body" "$(value description)"
check "pr: base is the PR's base branch" test "$(value base)" = release
git worktree remove --force "$(value worktree)"

GH_STUB_AUTH=1 run pr "https://github.com/acme/widgets/pull/7" "$tmp/s2"
check "pr without gh: falls back to the default branch" test "$(value base)" = origin/main
check "pr without gh: says there is no description" grep -q '^description: none' "$tmp/out"
check "pr without gh: the worktree holds the PR head" test -f "$(value worktree)/in-pr.txt"
git worktree remove --force "$(value worktree)"

run branch feature/one "$tmp/s3"
check "branch: a branch that is not checked out gets a worktree" test -f "$(value worktree)/on-feature.txt"
check "branch: the diff holds the branch's file" grep -q on-feature.txt "$(value diff)"
check "branch: the commits are listed" grep -q "add on-feature.txt" "$(value commits)"
git worktree remove --force "$(value worktree)"

git checkout -q feature/one
run branch feature/one "$tmp/s4"
check "branch: the checked out branch gets no worktree" grep -q '^worktree: none' "$tmp/out"

echo edited >> on-main.txt
echo new > "untracked file.txt"
run changes "$tmp/s5"
check "changes: the committed change is in the diff" grep -q on-feature.txt "$(value diff)"
check "changes: the uncommitted edit is in the diff" grep -q '^+edited' "$(value diff)"
check "changes: an untracked file is in the diff" grep -q '^+new' "$(value diff)"
check "changes: an untracked file is listed" grep -q 'untracked file.txt' "$(value files)"

git checkout -q -- on-main.txt
rm "untracked file.txt"
git checkout -q main
check "changes: nothing changed is an error" bash -c "! bash '$script' changes '$tmp/s6' 2> /dev/null"
check "a missing mode prints the usage" bash -c "bash '$script' 2>&1 | grep -q 'resolve-target.sh pr'"

exit "$failed"
