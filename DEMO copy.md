# Live demo: API contract check (Stage 1, advisory)

This repo (`contract-demo-api`, FastAPI) and its partner (`contract-demo-web`, Next.js)
show the Stage 1 workflow end to end: a backend PR that changes the API gets one
comment, linked to one issue in the frontend repo. **Nothing blocks a merge.**

## One-time setup (about 10 minutes)

1. **Token.** Create a fine-grained personal access token limited to the two demo repos:
   *Contents: Read-only* and *Issues: Read and write*.
2. **Backend repo** (this one), *Settings → Secrets and variables → Actions*:
   - Secret `CONTRACT_BOT_TOKEN` = the token
   - Variable `FRONTEND_REPO` = `<owner>/contract-demo-web`
3. **Frontend repo**, same place:
   - Secret `CONTRACT_BOT_TOKEN` = the same token
   - Variable `BACKEND_REPO` = `<owner>/contract-demo-api`
4. **Backend → Actions → "Demo setup" → Run workflow** (branch `dev`).
   It commits `openapi.json`, tags `demo-baseline`, and builds the `demo/*` branches.
5. **Frontend → Actions → "Bootstrap" → Run workflow** (branch `dev`).
   It creates the lockfile, syncs the contract, generates types and creates the labels.
6. Optional dry run: open one PR (below) and check that the comment and issue appear.

## Before the meeting

- Run **Demo setup** again (it closes old demo PRs and issues and rebuilds the branches).
- Have two browser tabs open: the backend repo's *Pull requests*, and the frontend repo's *Issues*.
- Keep the click-through backup page open in a third tab, in case Wi-Fi or GitHub misbehaves:
  https://claude.ai/artifact/4Wu4YViRU1hxnUQKJbDBEz (same five scenarios, with Merge and Close buttons for the lifecycle).

## The demo (about 8 minutes)

Every comment opens with a blue **Note** banner saying the check is advisory. In the Actions tab, each run shows the orchestrator's graph: detect, then breaking and frontend in parallel, then report.

Open each PR with the command shown in the Demo setup run summary (or from the GitHub UI:
*Compare & pull request*, base `dev`). The check takes about 2 minutes, so open the next
PR while the previous one runs.

| # | Branch | Change | What appears | What to say |
| --- | --- | --- | --- | --- |
| 1 | `demo/docs-only` | Docstring only | Nothing: no comment, no issue | "It only speaks up when the contract really changes." |
| 2 | `demo/additive` | New optional `avatar_url` | Comment with a green **Tip** banner + frontend issue `api-impact:additive` | "Frontend learns about new fields without anyone remembering to tell them." |
| 3 | `demo/breaking-unused` | Removes `Order.status` | Comment with a yellow **Warning** banner: breaking, frontend still compiles; issue `api-impact:breaking` | "Breaking for the API, but our frontend doesn't read `status`. The type-check proves it." |
| 4 | `demo/breaks-frontend` | Renames `email` → `email_address` | Comment with a red **Caution** banner, plus the exact file and line; issue `api-impact:breaks-frontend` | "This is the bug we hit today, caught in the backend PR, with the line that breaks." |
| 5 | `demo/stale-spec` | Adds `phone`, forgot to regenerate | Extra **Warning** banner about the stale `openapi.json`; impact still correct | "Even if someone forgets the regenerate step, the check reads the code." |

**Show the lifecycle (optional):**
- Merge PR 4 → the frontend issue flips to `backend:merged` with "action required now".
- Close PR 2 without merging → its issue closes as `backend:abandoned`.
- Push a revert to a PR branch → its issue closes and the comment says "no longer changes the API".

**Close with the merge button:** point out that every PR stayed mergeable. That's Stage 1.

## Reset after the demo

Backend → Actions → **Demo setup** → Run workflow, with **reset dev** ticked if you merged anything.

## If something goes wrong

| Symptom | Likely cause |
| --- | --- |
| No workflow run on the PR | PR was opened by a workflow token, or the branch only touched `demo/**` |
| Comment says "couldn't check: could not check out" | `CONTRACT_BOT_TOKEN` or `FRONTEND_REPO` not set |
| Comment says "frontend not yet onboarded" | Frontend **Bootstrap** not run yet |
| "Frontend issue: couldn't be created" | Token lacks *Issues: Read and write* on the frontend repo |
| oasdiff step errors | Docker image pull failed; re-run the job |
