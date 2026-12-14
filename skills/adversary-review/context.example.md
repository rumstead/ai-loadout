# Adversary review context

Copy to `~/.agents/context/adversary-review.md`. It lives outside the skill folder, so installs and upgrades leave it alone. Anything here overrides the skill's defaults.

## Reviewers

Tried top to bottom. The first one whose CLI is installed and whose model comes from a different provider than the session's runs the review. With no usable row, the reviewer is a fresh subagent on the session's own model.

| CLI | Model |
|-----|-------|
| `copilot` | `<model id, as copilot --model takes it>` |
| `opencode` | `<provider/model, as opencode models prints it>` |

## Keep local

Repos or paths whose content never goes to another CLI. A review of one of these, or one whose context pack reads from one, uses a subagent in the session's own harness.

- `<repo name or path>`
