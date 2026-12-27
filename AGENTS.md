# PrintLab · Agent workspace guide

PrintLab targets Mac / Windows, Codex and Bambu Lab printers. Follow the user's current request. Verify the project state and facts, then choose the simplest viable method.

English is the primary language for maintained project instructions. Communicate in the user's preferred language; preserve original user statements, device UI labels and historical evidence. See `docs/LANGUAGE.md` for remaining Chinese content and migration boundaries.

## First installation

Read `docs/AGENT_START.md` for setup, verification and role creation. Installation details are in `docs/SETUP.md`, third-party sources in `docs/DEPENDENCIES.md`, and device support in `docs/PRINTING.md`. Within the user's authorization, obtain third-party tools independently from their original authors and record versions and verification results. Setup downloads workbench dependencies from PyPI/npm.

The workspace root is this checkout. The Mac CLI is `./Harness/bin/printlab`; Windows uses `Harness/bin/printlab.ps1`. Check current `--help` before choosing arguments. Continue existing models, environments and user configuration.

## Every handoff

1. Read `Context/profile.md`, `Context/workflow.md`, `Context/agent-policy.json`, `Context/taste.md` and `Library/Devices/X2D/device.json`. Some files exist only after initialization.
2. For the target project, read `project.json`, `brief.md`, `decisions.md` and the handoff referenced by `latest_session`. `printlab context PROJECT_ID` gathers the shared context.
3. Report the project, current version, confirmed choices, remaining uncertainties and next action.
4. Finish with `printlab handoff`, recording results, checks, problems and next steps. Use current command help.

## Roles and persistent records

Sarah handles devices, materials, faults and accessories. Mike maintains the workbench, tools and workflow. Each object has its own task group. Prompts are in `docs/ROLES.md`. Roles share files and commands; available models depend on the user's agent environment. Create chats or delegate to subagents only when the user explicitly requests it.

Initialization creates `Context/team.md` for the actual team description. Resumable onboarding, role entry points and readback evidence live in `Context/onboarding.json`. Follow `docs/ONBOARDING.md` to find existing chats, create missing Mike/Sarah roles and read back their real introductions and shared context. An existing Sara entry is the same role under its earlier name. When the installation request explicitly includes automatic team creation, proceed; record a specific pending task if the host lacks the capability. Project assignments remain in `Review/team.md`.

Append shared notes with `workspace note` and confirm devices with `workspace device`, supplying the current hash and rereading after conflicts. Register user-confirmed inventory through `material-intake` in Bambuddy. Before image generation, run `constraints capture PROJECT_ID` to preserve device, material and requirement sources. Before CAD or slicing, use `context` to check changes and update affected design records. Unknown facts remain unverified.

- `Context/`: workflow, preferences and lessons; preferences require explicit user feedback.
- `Project/`: requirements, source models, candidates, released versions, slices, receipts and physical reviews.
- `Library/`: the user's devices, material knowledge, inspiration and sources.
- `Templates/Project/`: templates for new projects.
- `Runtime/`: local configuration, credentials, caches and third-party environments.

User data and credentials stay local. Review staged changes before committing source; exclude real device information, chats and personal records. General lessons may be shared when their reasoning applies across printers and their conditions and limits are stated. Do not turn an individual's aesthetic choices, material recipes or single-machine results into universal defaults; see `Context/lessons.md`.

## Design and printing

During design, read `printlab colors get PROJECT_ID` before proposing materials. Use the [design colors protocol](docs/DESIGN_COLORS.md) and the workspace's `colors_*` MCP tools or CLI to define concept parts, propose inventory-based palettes and reread the user's confirmed design. Preserve named mesh nodes and recheck after geometry changes. A color confirmation does not authorize printing.

Choose the workflow track in `Context/workflow.md` and `Skills/printlab-workflow/SKILL.md`: A for dimension-driven functional CAD, B for appearance-led design/remix, or C for an existing model. A and unchanged C do not require AI concepts. B follows the two image selections in `Context/image-to-print.md`, or the explicitly recorded function-first alternative. Continue completed choices; do not restart selection after a handoff. Compare real model geometry with the chosen target. Check interfaces, tolerances, insertion paths, wall thickness and loads independently. Preserve editable sources; test pieces and finished parts share interface parameters, as described in `Context/cad-master-design.md`.

All tracks retain the project ID, immutable revision, source records, real GLB/cover previews and a controlled J-numbered slice. Geometry-only 3MF imports do not preserve an author's editable color, material or slicer configuration. For final manufacture, review quality, reliability, total print time, support-removal access, material changes and post-processing. Record actual slicing comparisons using `Templates/Project/Review/x2d-final-review.md`.

Printing approval binds the specific model version, sliced file, device, materials and current clear-plate evidence. Use the same task record through `printlab approve / submit / reconcile`. Installation, modeling, slicing and tests do not operate the device. Before sending, inspect existing tasks; reconcile an unknown outcome to avoid a duplicate print. Before configuring permissions, run `printlab dispatch-plan` with the confirmed model, feeding route and user choices. Evaluate Bambuddy first and recommend only the permissions it needs. Explain the effect of LAN Only / Developer Mode on cloud features and let the user choose. If permission is declined, the combination is unsupported or preflight fails, prepare the official Studio fallback described in `docs/PRINTING.md`; if Studio automation remains unavailable, hand off to manual sending. Unknown upload, queue or send results must be reconciled before changing routes. See `Context/official-studio-dispatch.md`.

After the device finishes, inspect the physical part. Record acceptance only after the user confirms fit, appearance, strength or actual use.

For Studio errors `noWindowsAvailable`, `timeoutReached` or `Computer Use is not active`, read `docs/STUDIO_COMPUTER_USE.md`. Attempt at most one lightweight window-recovery round, with one action per call. Reuse a correct existing slice; prefer a verified official CLI when slicing is needed. On Mac, the general `studio-bridge windows / recover / open-file / open-panel` commands can reach send preparation. Do not apply X2D final-send automation or an AMS queue route to an A1 without AMS / using Ext. Record manual handoff separately from automatic dispatch. Reconcile an unknown result rather than resending through another tool.

## Third-party sources and publishing

Follow `docs/DEPENDENCIES.md`. Obtain third-party code, skills, weights, author models, applications and plugins independently from their original projects, retaining author attribution and licenses. PrintLab's noncommercial license covers only its original code and documentation. Publishing a model is a separate user request: check each model's sources and permissions.

## Existing apps and account synchronization

Before setup, record the Handy, Studio, Bambu Cloud and MakerWorld features the user already relies on. Preserve logins, network mode and existing credential scopes. Create a dedicated read credential for PrintLab. If the user needs cloud features, explain the specific effects of LAN Only / Developer Mode and confirm the chosen route. Use `docs/SYNC_TROUBLESHOOTING.md` to check history/collection sources, coverage dates and continued operation of existing apps. Importing old account history and MakerWorld account collections remains outside the current scope. Recover missing archive images with `printlab history-recover` as described in `docs/PREVIEW_RECOVERY.md`, recording sources and counts.

## Fork branches and sync (ADolkun/PrintLab)

This repository is a public fork of `AFangTeam/PrintLab`. Keep this procedure here and do not restate it elsewhere.

- Remotes: `origin` is the fork (`git@github.com:ADolkun/PrintLab.git`); `upstream` is the original (`https://github.com/AFangTeam/PrintLab.git`).
- `main`: clean mirror of `AFangTeam/PrintLab:main`. Do not develop here or target fork PRs at it; sync by fast-forward only.
- `printlab`: the fork's default branch, carrying the fork's changes. Cut feature branches from it, named `albert/<topic>`, and open PRs into `ADolkun/PrintLab:printlab`.
- Fixes for the original author: branch from clean `main` and open a separate PR to `AFangTeam/PrintLab:main`.

```bash
git fetch upstream origin
git switch main
git merge --ff-only upstream/main
# main carries upstream's desktop.yml, which asks for a Mac, and GitHub switches a workflow off for the whole
# repository only: off for this push, on again a minute after it, also when the push fails.
gh workflow disable desktop.yml -R ADolkun/PrintLab
git push origin main
sleep 60
gh workflow enable desktop.yml -R ADolkun/PrintLab

git switch printlab
git pull --ff-only origin printlab
git switch -c sync-main-into-printlab-YYYYMMDD
git merge main
git push -u origin HEAD
gh pr create --repo ADolkun/PrintLab --base printlab --head sync-main-into-printlab-YYYYMMDD
```

Merge sync PRs with a merge commit, not squash or rebase. Every edit to an upstream-owned file risks a conflict on the next sync; `git diff --stat upstream/main...HEAD -- <path>` is empty for a file that is still upstream's. When a live checkout is in use, run the sync in a scratch `git worktree` of `main` instead of switching branches, and push `main` from there: a `printlab`-based checkout refuses to push a commit it does not have checked out, and `main`, with no `lefthook.yml`, runs no checks, so push nothing else from it.

README conflicts on a sync: `README.md` is the fork's own English README, so ours wins: `git checkout --ours README.md && git add README.md` while `printlab` is the merge target. Port a new upstream fact from its `README.md` into ours by hand rather than merging the file, and keep the fork notice, the credit to AFangTeam and the links to `LICENSE.md` and `NOTICE.txt` intact.

The fork is public. Before pushing, check that local data such as `Runtime/`, `Project/`, `Context/profile.md` and `Library/Devices/` stays excluded by `.gitignore`; that under `.claude/` only `.claude/settings.json` is tracked, and a checkout's `.git/info/exclude` may name the local skills and local settings there, never all of `.claude/`; and that new commits contain no device serial numbers, access codes, IP or MAC addresses, API keys or account emails.

## Fork checks

`uv run --locked --project tools lefthook run check` checks everything of ours: each line of a file upstream lacks, and each line we changed in upstream's files, compared with `origin/main`. Keep a finding with `# noqa: CODE -- reason` or `# pyrefly: ignore[name] -- reason` on its line, or with an `[[off]]` and its reason in `.standards.toml`. Run `uv run --locked --project tools lefthook install` once per clone, and again when `lefthook.yml` gains a hook.

A new JavaScript file of ours is refused (`new-javascript`): write TypeScript. New TypeScript gets only the comment and suppression rules here, since the repository has no linter for it, so whoever adds the first TypeScript file adds one.

The Mac-only jobs of `check`, tagged `macos`, run at the push and at landing on the owner's Mac; on GitHub only Dependabot's pull requests get them, as the job `macOS tests`. A push to `printlab` runs everything on a Mac. When GitHub has no Mac for one of these runs, `.github/workflows/rerun-missing-mac.yml` starts the job again, up to twenty attempts: leave that red commit to it, and cancel the run to end the attempts.

<!-- stack-intel:begin agents -->

## Which tool answers what

- Which backend handler a frontend call hits, and orphaned routes: stack-intel `route_match`, `route_unmatched`.
- Which guards a route has, and which routes a dependency guards: stack-intel `di_deps`, `di_reverse`.
- Whether docs and agent files still match the code: `uvx -p 3.14 'stack-intel[locked]@latest' doc-check`.
- What a change touches in docs and agent files: `uvx -p 3.14 'stack-intel[locked]@latest' doc-impact`.
- Definitions, references and callers of a Python or TypeScript name in repository files: stack-intel `symbol_resolve`, `symbol_refs`. Rename impact, types of expressions, errors while editing, every other language and installed packages: LSP.
- LSP needs the Claude Code code-intelligence plugins for Python and TypeScript; confirm a no-references answer with `rg`.
- If uv finds no solution for `stack-intel[locked]`, use `uvx -p 3.14 stack-intel@latest`.
- A known identifier or literal: `rg` with a path.

<!-- stack-intel:end agents -->
