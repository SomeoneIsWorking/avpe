---
id: 18
title: Provision the project dependency prefix from the launcher
status: resolved
symptom: A fresh checkout has no build/deps Qt prefix, so prepare must provision it before configuring the AVPE target
state_items: S012
tags: launcher,dependencies,qt,provisioning
created: 2026-08-28
updated: 2026-12-30
---

## Root cause

The launcher knows the vendored PCSX2 dependency workflow but does not invoke
it; `build/deps` is treated as a pre-existing developer artifact.

## What was tried / dead ends

The workflow is vendor-owned and already contains the authoritative source
versions, hashes, and build flags. Duplicating its dependency list in AVPE
would create a second authority.

## Resolution

`src/avpe/dependency_prefix.py` now selects the tracked Linux or macOS PCSX2
dependency workflow, runs it under the top-level `build/` root with
`BUILD_FFMPEG=0`, refuses
missing build tools with a platform-specific package command, and validates
the resulting Qt prefix. `prepare_product()` invokes this owner before
configuring AVPE. The vendor workflow remains the authority for source
versions, hashes, and dependency build flags.

The command path is covered by tests. From nothing it runs on hosted computers, whose first run has no libraries yet: Linux in
`linux-package.yml` (through `prepare_product_package`), the Mac in `arm64-check.yml` part `app`. Windows has its own (`src/avpe/windows_dependencies.py`).
