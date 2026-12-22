# Lenses

A lens is one question the reviewer tries to answer with a concrete failure. Pick three to five for the target's types, starting with the first lens of each type. A target with two types takes lenses from both. Copy the question into the brief as written.

## Premise

These are not picks. All three go into every brief, as written, under its `## Premise` heading.

| Question |
|----------|
| What problem is the target solving, and what in the repo shows the problem exists? What does doing nothing cost? |
| What is the smallest change to something the repo already runs that reaches the same goal? |
| What do other teams with this problem commonly use, and does the target weigh it? |

## Decision (ADR, RFC, design doc, plan)

| Lens | Question |
|------|----------|
| Contradicted claim | Which file in the repo already contradicts something the document says is true or will be true? |
| Unstated assumption | What has to be true for this to work that the document never says, and what happens when it is false? |
| Prior decision | Which accepted decision does this conflict with without superseding it? |
| Failure inversion | What exact sequence of events under this design ends in data loss, inconsistent state, or a deadlock? |
| Reversal | After a month in production, what does undoing this cost, and what cannot be undone? |
| Scale step | Which claim stops holding at ten times the tenants, data, or request rate, and what breaks first? State the numbers you assumed and where they came from. |

## Infra (Helm, Terraform, manifests, CI, network or access policy)

| Lens | Question |
|------|----------|
| Enforced or assumed | For each boundary the setup relies on (tenant, network, permission, resource), does the platform enforce it, or does it hold only while every application behaves? |
| Blast radius | When this component is down or partitioned, what else stops, and is there a dependency cycle that blocks recovery? |
| Shared state | Which queue, pool, worker, cache, or quota is shared, and how does one consumer starve or read another through it? |
| Partial rollout | What state is the system in halfway through a deploy, with two versions running, or after a rollback that follows a migration? |
| Drift | Which value is set in two places, which default differs by environment, and which ordering does a sync depend on without declaring it? |
| Operability | When this fails, which signal fires, who sees it, and does a written rollback step exist for it? |

## Change (PR, branch, diff)

| Lens | Question |
|------|----------|
| Claim against diff | Does the change do everything its description says, and nothing the description leaves out? |
| Broken assumption elsewhere | What outside the diff still assumes the old behavior: callers, stored data, config, other services? |
| Failure sequence | What order of events (a retry, a crash between two writes, two requests at once, a partial failure) leaves bad state? |
| Rollback | Can this be reverted after it has run in production, given the data it wrote, the migrations it ran, and the flags it reads? |
| Tests prove it | Would the tests fail if the change's central claim were false? |

## Doc (README, runbook, guide)

| Lens | Question |
|------|----------|
| Follow it literally | A reader who runs each step exactly as written: where do they get stuck or do damage? Which command, path, or flag does not exist in the repo? |
| False statement | Which statement about behavior does the code contradict? |
| Stale reference | What does it mention that has been removed or renamed? |
| Missing precondition | What does the author know that the reader needs and is never told? |
| Failure path | When a step fails, what does the document tell the reader to do? |
