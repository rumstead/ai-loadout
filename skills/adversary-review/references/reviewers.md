# Running the Reviewer

Every route gets the same brief file. Run a CLI reviewer from the repository root (or the scratch worktree). Limit the run to ten minutes with your command tool's own timeout, or with a `timeout 600` prefix where that command exists. The reviewer's output goes to a file that you read once the command exits. When the harness moves a long command to the background, wait for it to exit: do not start verifying on partial output.

`<brief>` is the absolute path of the brief and `<scratch>` the directory it sits in.

What the reviewer may do to check a finding depends on the route:

| Route | Edit files | Shell | Web |
|-------|------------|-------|-----|
| `copilot`, `opencode` | in its scratch copy only | yes, with `git push` and `git commit` denied | yes |
| Subagent with the `adversary` agent | no | no | yes |

The deny rules on a CLI route are a guardrail. They match the command as typed, so `sh -c 'git commit'` gets past them, and a shell command can write outside the scratch copy. The reviewer is told to stay in its copy; nothing forces a shell to.

## The scratch copy

A CLI reviewer never works in the user's checkout. Give it a copy under `<scratch>` and run it from there:

```bash
# a commit, branch, or PR head
git worktree add --detach <scratch>/copy <ref>

# the working tree, uncommitted changes included
git worktree add --detach <scratch>/copy "$(git stash create)"   # HEAD when stash create prints nothing
git ls-files --others --exclude-standard -z | xargs -0 -I{} cp --parents {} <scratch>/copy/

# not a git repository
cp -R <root> <scratch>/copy

# an entry point in another repo, as a snapshot with no git link back to it
mkdir -p <scratch>/copy/<name> && git -C <other repo> archive HEAD | tar -x -C <scratch>/copy/<name>   # cp -R when it is not a git repository
```

A PR target already has a scratch worktree from step 1, and that is the copy. `<copy>` below is its absolute path and `<root>` the user's checkout.

## Another model through a CLI

Before you run either CLI, reread the user's request. When it limits the route ("keep it local", "use a subagent", "no other CLI"), stop here and start a subagent.

Go down the reviewers in the context file and take the first one whose CLI is on `PATH` and whose model comes from a different provider than the session's. The order is the user's preference, so an earlier row wins over a later row for the harness you are running in. A model id of `auto` is skipped, since it can resolve to the session's own provider.

### `copilot`

Run from `<copy>`:

```bash
copilot -p "Read the brief at <brief> and follow it exactly." \
  --model <model> \
  --allow-tool='write(<copy>/**)' --deny-tool='write(<root>/**)' \
  --allow-tool=shell --deny-tool='shell(git push)' --deny-tool='shell(git commit)' \
  --allow-all-urls --add-dir <scratch> --no-ask-user -s \
  > <scratch>/review.md 2> <scratch>/review.err
```

Deny rules win over every allow rule. `-s` prints the reply without usage stats.

### `opencode`

Copy `references/opencode-agent.md` from this skill to `<copy>/.opencode/agents/adversary-scratch.md`, then run from `<copy>`:

```bash
opencode run --standalone --auto --agent adversary-scratch --model <provider/model> \
  -f <brief> "Follow the attached brief exactly." \
  > <scratch>/review.md 2> <scratch>/review.err
```

The agent denies everything outside `<copy>`, launching other agents, `git push`, and `git commit`. `--auto` approves what the agent does not deny, since nobody is there to answer a prompt. `--standalone` keeps the run from leaving the background server up. The output file carries the tool trace and color codes ahead of the reply, so read it from the `Reviewer:` line on.

### Running inside Copilot CLI or OpenCode

The same commands work from inside either harness, since both can start a child run on a model other than the session's. The model still has to come from a different provider than the session's.

## A fresh subagent in this harness

Start one subagent, with the `adversary` agent when it is installed and otherwise the most restricted read-only agent type the harness has. It reads the user's checkout and gets no scratch copy. Its whole prompt is:

```
Read the brief at <brief> and follow it exactly. Return the output the brief asks for and nothing else.
```

A subagent that cannot read the scratch directory gets the brief's text as its prompt in place of the path. Either way the prompt carries nothing from your own reading of the target.

## Inline

With no CLI reviewer and no subagent tool, finish steps 1 to 5 and write them down first. Then follow the reviewer's brief yourself, premise questions included, and produce its output before you start verifying. The report header says `inline`.
