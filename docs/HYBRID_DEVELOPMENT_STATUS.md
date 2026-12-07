# HYBRID_DEVELOPMENT_STATUS

- **Upstream Commit**: `dafb28b207a4c0f96235a3789f289d5c843025a2`
- **Spec Repo Branch**: `feat/hybrid-viewer-core` (PR #1 `open`)
- **Last Updated**: 2026-12-07
- **Viewer Development Branch**: `danggiatri6-spec/sl-hybrid-viewer:hybridworld-dev`
- **Latest Viewer Input Commit**: `34c0f8a55ec9b422539666b588bfe1f600358168`

## Current Status Summary

| Area | Status | Honest Evidence Level |
|---|---|---|
| M0 (Source Investigation) | **PASS** | Local `secondlife/viewer` commit `dafb28b207a4c0f96235a3789f289d5c843025a2` |
| Full Viewer Build (`ReleaseOS` Cloud CI) | **PASS** | GitHub Actions `windows-2022` Run `47741874963` (`c078bbe`) built `SecondLifeViewer.exe` / `secondlife-bin.exe` & uploaded `sl-hybrid-viewer-win64-release` |
| Full Viewer Build (Local Machine) | **BLOCKED** | Local VS2022 missing MSVC v143 + MSBuild (`logs/p1_build_check.log`); UAC required |
| Pluggable Hybrid Infrastructure & Patch | **PASS (Build + Unit)** | `HybridWorldCoreTests` + `verify_patch.py` pass locally and in CI |
| Experimental Sync Client & Server | **PASS (Standalone/CI)** | C++ 2-client & Python 2-client WebSocket tests pass locally and in CI |
| Real GUI Launch, SL Login & In-World Validation | **PARTIAL PASS (Windows 10)** | `c078bbe` verified on Win10 (`GTX 970`): G01–G02, G04, G07 **PASS** (3x `Entered`/`Exited HybridWorld mode` without crash); G05–G06 found real bugs (`spawn_pos={0,0,0}` displaces self avatar away from camera, local glTF mesh not visible in frame); G08 `NOT TESTED` in `docs/GUI_ACCEPTANCE_CHECKLIST.md` |


## P0 Input Isolation — Source Updated, Runtime Pending

The Viewer source branch now includes the following focused changes:

- `llviewerinput.cpp`: mark HybridWorld-consumed movement key-down events in `mKeyHandledByUI` so `scanKey()` does not also dispatch SL movement bindings while the key is held.
- `llviewerwindow.cpp`: clear HybridWorld held-key state on window deactivation, protecting against lost key-up events.
- `hybridworld_input_router.*`: route W/A/S/D and arrow keys; E/Page Up jump; Shift run; Space clears movement state in keeping with SL's default stop-movement binding. The router interface now uses the canonical `KEY` type and includes its keyboard definitions directly.

Relevant Viewer commits:
- Input consumption: `6dd6a13cc93a990ead5efe674a5fa5cd71e514b2`
- Window focus-loss cleanup: `97e9267f5cb66751dd0fbf625bbe86c83d5d6b78`
- Movement-key mapping: `5ef728e79f803d14084be3a2fcbd3a79dbd3719d`
- Keyboard interface/type and Space semantics: `3c82b93614bceb409cfe8f0898b6adcade56a0fb`, `05b32988ca2263a80b152a53e702a0e6bfa86305`
- Pass canonical `KEY` values directly at Viewer call sites: `34c0f8a55ec9b422539666b588bfe1f600358168`

**Evidence boundary:** these are source-level changes only. No local MSBuild compile or post-change GUI test has been performed in this session. The acceptance checklist records the required Windows regression steps; G04–G08 must not be promoted based on source inspection alone.
