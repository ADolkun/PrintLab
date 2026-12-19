<div align="center">

<img src="docs/images/logo.svg" alt="PrintLab logo" width="112" height="112">

# PrintLab

**Turn an idea into something you can hold: design, slice, confirm the plate is clear and print, from one local workbench.**

[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-blue?style=flat-square)](LICENSE.md)
[![Upstream: AFangTeam/PrintLab](https://img.shields.io/badge/upstream-AFangTeam%2FPrintLab-181717?style=flat-square&logo=github)](https://github.com/AFangTeam/PrintLab)
[![Synced with upstream v0.7.0+1](https://img.shields.io/badge/synced%20with%20upstream-v0.7.0%2B1-2ea44f?style=flat-square)](https://github.com/AFangTeam/PrintLab/commit/6e35e51)
[![Printers: Bambu Lab](https://img.shields.io/badge/printers-Bambu%20Lab-00ae42?style=flat-square)](docs/PRINTING.md)

English · [简体中文](README.zh-CN.md)

[How it works](#how-it-works) · [See it](#see-it) · [Quick start](#quick-start) · [This fork](#about-this-fork) · [Docs](#go-deeper) · [License](#license-and-credit)

</div>

> **This is a fork.** PrintLab was created by **AFangTeam / 阿方 (Eric)**; the original lives at [AFangTeam/PrintLab](https://github.com/AFangTeam/PrintLab). This fork tracks it and adds a few printing-flow changes, listed [below](#about-this-fork). Credit for the workbench, workflow and documents goes to the original author.

## What it is

PrintLab is a 3D-printing workbench and collaboration workflow for **Mac / Windows + Codex (or another coding agent) + Bambu Lab printers**. You describe what you want to make; the agent and you work through design, CAD, slicing, materials and print records in one local workspace, and the web workbench shows the results.

- Your projects, device records, credentials and print history are local files that git ignores. The agent you use, Bambu Studio and any cloud features you turn on can send data off your machine; check their own terms.
- Printer status, filament and print records come from [Bambuddy](https://github.com/maziggy/bambuddy); modeling uses [Text-to-CAD](https://github.com/earthtojake/text-to-cad); slicing and the official send path use [Bambu Studio](https://github.com/bambulab/BambuStudio). PrintLab ties them together.
- Setup never authorizes a print. Each print needs your approval of one specific model version, sliced file, device and set of materials.

## How it works

```mermaid
flowchart LR
    A["Model<br/>idea → CAD revision"] --> B["Slice<br/>controlled J-numbered 3MF"]
    B --> C["Plate-clear confirmation<br/>you or your agent look at<br/>the plate and attest"]
    C --> D["Print<br/>approve → submit via<br/>Bambuddy queue"]
    D -. "inspect the part,<br/>record feedback" .-> A
```

| Step | What happens | Where it is recorded |
| --- | --- | --- |
| **Model** | Pick a track: dimension-driven CAD, appearance-led design, or an existing model. Every revision keeps its sources and real previews. | `Project/<id>/` (local) |
| **Slice** | A controlled slice gets a J-number and keeps its profiles and log. | `Project/<id>/Print/J…/` |
| **Plate clear** | You or your agent judge that the build plate is empty, for example from the printer camera or in person, and say so when approving. PrintLab does not inspect the plate; it records that judgment as `plate_clear` in the approval and refuses to approve without it. | the job's `approval.json` |
| **Print** | `printlab approve` binds the job to one file, device and materials; `printlab submit` preflights, and with `--execute` sends it through the Bambuddy queue (or hands off to official Studio). | `dispatch.json`, `printlab reconcile` for unknown outcomes |

The full flow, including the two image-selection steps for new shapes, is in the [workflow](Context/workflow.md) and the [printing guide](docs/PRINTING.md).

## See it

Real screens from a working setup (a Bambu Lab P1S, with Bambuddy and the workbench running locally).

**The workbench.** Printed models from your history, next to your projects, queue, devices and notes. The interface text is currently Chinese ([language policy](docs/LANGUAGE.md)).

![PrintLab workbench overview: a gallery of printed models with sidebar navigation for projects, print history, materials and devices](docs/images/workbench.jpg)

**Bambuddy.** The print archive: every captured print with its time, weight, layers and material. Bambuddy also runs the print queue and the printer status that PrintLab reads.

![Bambuddy archive page showing nine captured prints as cards with thumbnails, duration, filament weight and layer count](docs/images/bambuddy.jpg)

<table>
<tr>
<td width="38%" valign="top">

**A sliced plate.** The preview of the controlled slice that was sent: two soap dishes on one plate.

<img src="docs/images/sliced-plate.png" alt="Sliced-plate preview: two green soap dishes with drain grooves, arranged on one plate" width="100%">

</td>
<td width="62%" valign="top">

**A camera frame for the plate-clear judgment.** The chamber camera after a print finished. The plate has to be empty before the next job is approved; here two finished parts are still on it, so it is not clear.

<img src="docs/images/plate-check-camera.jpg" alt="Printer chamber camera frame after a print: two finished parts still sit on the build plate" width="100%">

</td>
</tr>
</table>

PrintLab ships no camera tooling. The frame comes from the printer's camera (for example through Bambuddy), and deciding the plate is clear stays with you or your agent.

## Quick start

You need Python 3.11+ and Node.js 22+ (macOS 14+ or Windows). Bambuddy is installed separately if you want device status, print history and the queue.

```bash
git clone https://github.com/ADolkun/PrintLab.git
cd PrintLab
bash scripts/setup.sh
bash scripts/start.sh
```

Open <http://127.0.0.1:8018>. Setup creates an empty workspace and local configuration, and running it again keeps your settings. On Windows, use `scripts\setup.ps1` and `scripts\start.ps1` ([Windows guide](docs/WINDOWS.md)).

`printlab` is the command line: `./Harness/bin/printlab --help` on Mac, `Harness/bin/printlab.ps1` on Windows.

Prefer to have your agent do it? Give Codex or another agent with a terminal this prompt:

> Install https://github.com/ADolkun/PrintLab and set up my workbench and team following the repository's agent guide.

Next: add your printer and Bambuddy address in `Runtime/config.json` ([Bambuddy setup](docs/BAMBUDDY_SETUP.md), [connections](docs/CONNECTIONS.md)), then answer the [first-run questionnaire](docs/FIRST_RUN.md) before your first design.

Which branch to use and how upstream updates are merged are described in [AGENTS.md](AGENTS.md).

## About this fork

This fork follows upstream, currently [v0.7.0 plus one later commit](https://github.com/AFangTeam/PrintLab/commit/6e35e51), and keeps its changes small and separate. What it adds:

- **Printing from the `FINISH` state.** After a print finishes, some printers (a P1S, for one) keep reporting `FINISH` until the next job starts. The Bambuddy queue route now accepts that state, but only when the approval carries a fresh plate-clear confirmation for that exact job. Bambuddy's own `awaiting_plate_clear` flag still blocks the queue route.
- **Cancelled-queue transition.** After a stopped or failed PrintLab queue job, a P1S keeps reporting `FAILED` even once its end screen is dismissed. The next job is accepted only when the earlier job was a terminal PrintLab queue job on the same printer, the printer shows no errors, and the plate was confirmed clear after that job ended. Details are in `Harness/printlab/cancelled_transition.py`; both changes have tests under `Harness/tests/`.
- **Material and profile notes** under [`Library/Materials/`](Library/Materials/): a [fits table](Library/Materials/fits.md) (how much gap to model between mating parts, provisional, for a P1S with PLA) and a [print settings guide](Library/Materials/settings-guide.md) for choosing a process and filament profile.
- **A documented sync procedure** for pulling in upstream releases: see "Fork branches and sync" in [AGENTS.md](AGENTS.md).

Bambuddy can also send notifications (for example a webhook when a print finishes or fails). That is an optional Bambuddy feature you configure there, not part of PrintLab or this fork.

Fixes that belong to the original go to AFangTeam as separate pull requests against its `main`.

## Go deeper

| I want to… | Read |
| --- | --- |
| Install and verify | [SETUP](docs/SETUP.md) · [AGENT_START](docs/AGENT_START.md) · [VERIFICATION](docs/VERIFICATION.md) |
| Know how to talk to the agent and roles | [GETTING_STARTED](docs/GETTING_STARTED.md) · [ROLES](docs/ROLES.md) · [ONBOARDING](docs/ONBOARDING.md) |
| Print: routes, permissions, supported machines | [PRINTING](docs/PRINTING.md) · [MACHINE_SUPPORT](docs/MACHINE_SUPPORT.md) · [STUDIO_SETUP](docs/STUDIO_SETUP.md) |
| Choose colors | [DESIGN_COLORS](docs/DESIGN_COLORS.md) |
| Fix a problem | [TROUBLESHOOTING](docs/TROUBLESHOOTING.md) · [SYNC_TROUBLESHOOTING](docs/SYNC_TROUBLESHOOTING.md) · [STUDIO_COMPUTER_USE](docs/STUDIO_COMPUTER_USE.md) |
| Upgrade a workspace | [UPGRADING](docs/UPGRADING.md) · [WORKFLOW_SYNC](docs/WORKFLOW_SYNC.md) |
| Third-party tools and licenses | [DEPENDENCIES](docs/DEPENDENCIES.md) |
| Work on the fork, or contribute | [AGENTS.md](AGENTS.md) · [CONTRIBUTING](CONTRIBUTING.md) |

Currently supported printing paths: the Mac X2D sending helper targets Chinese Bambu Studio 02.08.02.61 with one main AMS filament; A1, A1 mini, P1S and X1 Carbon with AMS prefer the Bambuddy queue; A1 external-spool dispatch is not adapted. Everything else needs verification in your environment, see [PRINTING](docs/PRINTING.md).

To see the original author's walkthrough: [PrintLab demonstration by AFang EricFang on YouTube](https://www.youtube.com/watch?v=q7G8J5Tz0aQ) (Chinese audio) · [Bilibili](https://www.bilibili.com/video/BV1r1W26hEHg/).

## License and credit

PrintLab is created by **AFangTeam / 阿方 (Eric)** and licensed under the **[PolyForm Noncommercial License 1.0.0](LICENSE.md)**. Use, modification and redistribution are allowed for the noncommercial purposes the license defines; redistribution must include the license terms and the `Required Notice` lines in [NOTICE.txt](NOTICE.txt). Commercial use needs separate authorization from AFangTeam.

> Required Notice: Copyright (c) 2026 AFangTeam / 阿方 (Eric)
> Required Notice: PrintLab — https://github.com/AFangTeam/PrintLab

Third-party software is installed independently from its authors and keeps its own license: [Text-to-CAD](https://github.com/earthtojake/text-to-cad) (MIT), [Bambuddy](https://github.com/maziggy/bambuddy) (AGPL-3.0) and [Bambu Studio](https://github.com/bambulab/BambuStudio). Bambu Lab is a trademark of its owner; this project is not affiliated with or endorsed by Bambu Lab, Bambuddy, Text-to-CAD or their authors.
