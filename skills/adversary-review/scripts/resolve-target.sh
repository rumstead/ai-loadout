#!/usr/bin/env bash
set -euo pipefail

# Resolves a PR, a branch, or the working tree's changes into files a reviewer
# can read. Run it from inside the repository. Prints one `key: value` line per
# result.
#
#   resolve-target.sh pr <number or URL> <scratch dir>
#   resolve-target.sh branch <branch> <scratch dir>
#   resolve-target.sh changes <scratch dir>

die() {
  echo "resolve-target: $1" >&2
  exit 1
}

usage() {
  sed -n '8,10s/^# *//p' "${BASH_SOURCE[0]}" >&2
  exit 2
}

mode="${1:-}"
target=""
case "$mode" in
  pr | branch)
    [[ $# -eq 3 ]] || usage
    target="$2"
    scratch="$3"
    ;;
  changes)
    [[ $# -eq 2 ]] || usage
    scratch="$2"
    ;;
  *) usage ;;
esac

git rev-parse --git-dir > /dev/null 2>&1 || die "not inside a git repository"
root="$(git rev-parse --show-toplevel)"
mkdir -p "$scratch"
scratch="$(cd "$scratch" && pwd)"

# The default branch as a ref, from the remote's HEAD when it is set.
default_base() {
  local remote ref
  for remote in upstream origin; do
    ref="$(git symbolic-ref -q --short "refs/remotes/$remote/HEAD" || true)"
    if [[ -n "$ref" ]]; then
      echo "$ref"
      return
    fi
  done
  for ref in origin/main origin/master main master; do
    if git rev-parse -q --verify "$ref^{commit}" > /dev/null; then
      echo "$ref"
      return
    fi
  done
  die "no default branch found: tried the remote HEAD, main and master"
}

# The remote whose URL ends in <owner>/<repo>.
remote_for() {
  local slug="${1,,}" name url
  while read -r name url _; do
    url="${url%.git}"
    if [[ "${url,,}" == *"$slug" ]]; then
      echo "$name"
      return
    fi
  done < <(git remote -v | grep '(fetch)$')
  return 1
}

add_worktree() {
  [[ ! -e "$1" ]] || die "$1 already exists: remove it with git worktree remove --force"
  git worktree add -q --detach "$1" "$2"
}

# Writes <prefix>.diff, <prefix>.files and <prefix>.commits for merge-base..head.
write_range() {
  local prefix="$1" mb="$2" head="$3"
  git diff "$mb" "$head" > "$prefix.diff"
  git diff --name-status "$mb" "$head" > "$prefix.files"
  git log --format='%h %s%n%b' "$mb..$head" > "$prefix.commits"
}

report() {
  echo "diff: $1.diff"
  echo "files: $1.files"
  echo "commits: $1.commits"
  echo "base: $2"
  echo "merge-base: $3"
}

case "$mode" in
  pr)
    number="${target##*/}"
    [[ "$number" =~ ^[0-9]+$ ]] || die "not a PR number or URL: $target"
    prefix="$scratch/pr-$number"
    if command -v gh > /dev/null && gh auth status > /dev/null 2>&1; then
      meta="$(gh pr view "$target" --json url,baseRefName,title,body \
        --jq '.url, .baseRefName, "# \(.title)", "", .body')" || die "gh pr view $target failed"
      url="$(sed -n 1p <<< "$meta")"
      base="$(sed -n 2p <<< "$meta")"
      tail -n +3 <<< "$meta" > "$prefix-description.md"
      description="$prefix-description.md"
      slug="$(sed -E 's#^https?://[^/]+/([^/]+/[^/]+)/pull/.*#\1#' <<< "$url")"
      remote="$(remote_for "$slug")" || die "no remote points at $slug"
      git fetch -q "$remote" "$base" || die "could not fetch $base from $remote"
      base_sha="$(git rev-parse FETCH_HEAD)"
    else
      description="none (gh is missing or not logged in, so the base is the default branch)"
      remote=origin
      if git remote get-url upstream > /dev/null 2>&1; then remote=upstream; fi
      base="$(default_base)"
      base_sha="$(git rev-parse "$base")"
    fi
    git fetch -q "$remote" "pull/$number/head" || die "could not fetch pull/$number/head from $remote"
    head="$(git rev-parse FETCH_HEAD)"
    mb="$(git merge-base "$base_sha" "$head")" || die "PR $number shares no history with $base"
    add_worktree "$prefix-adversary" "$head"
    write_range "$prefix" "$mb" "$head"
    echo "worktree: $prefix-adversary"
    echo "description: $description"
    report "$prefix" "$base" "$mb"
    echo "head: $head"
    ;;
  branch)
    head="$(git rev-parse -q --verify "$target^{commit}")" || die "no such branch: $target"
    base="$(default_base)"
    mb="$(git merge-base "$base" "$head")" || die "$target shares no history with $base"
    prefix="$scratch/${target//\//-}"
    if [[ "$(git branch --show-current)" == "$target" ]]; then
      echo "worktree: none ($target is checked out at $root)"
    else
      add_worktree "$prefix-adversary" "$head"
      echo "worktree: $prefix-adversary"
    fi
    write_range "$prefix" "$mb" "$head"
    report "$prefix" "$base" "$mb"
    echo "head: $head"
    ;;
  changes)
    base="$(default_base)"
    mb="$(git merge-base "$base" HEAD)" || die "HEAD shares no history with $base"
    prefix="$scratch/changes"
    cd "$root"
    git diff "$mb" > "$prefix.diff"
    git diff --name-status "$mb" > "$prefix.files"
    while IFS= read -r -d '' path; do
      git diff --no-index -- /dev/null "$path" >> "$prefix.diff" || true
      printf '??\t%s\n' "$path" >> "$prefix.files"
    done < <(git ls-files --others --exclude-standard -z)
    git log --format='%h %s%n%b' "$mb..HEAD" > "$prefix.commits"
    [[ -s "$prefix.files" ]] || die "nothing differs from $base"
    echo "worktree: none (the changes are in $root)"
    report "$prefix" "$base" "$mb"
    ;;
esac
