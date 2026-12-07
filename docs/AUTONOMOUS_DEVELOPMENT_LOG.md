# AUTONOMOUS_DEVELOPMENT_LOG

- **Session Start**: 2026-12-07 01:49:27 +08:00
- **Repository**: `https://github.com/danggiatri6-spec/SL-Miniature-Viewer` (`J:\SL-Miniature-Viewer`)
- **Branch**: `feat/hybrid-viewer-core`
- **Upstream Viewer Workspace**: `J:\sl-hybrid-viewer` (`secondlife/viewer@dafb28b207a4c0f96235a3789f289d5c843025a2`)

## Log Entries

### [01:50] Phase 1 — Repository, PR, CI, and Patch Verification
- Verified local `feat/hybrid-viewer-core` and `origin/feat/hybrid-viewer-core` both at `15e3ae319e3e57a75fbc9cda79bee07e031cd96e`.
- Verified PR #1 (`open`, `mergeable_state: clean`).
- Verified `HybridWorld Core & Sync CI` (`47681374901` & `47681367843`) passed on `windows-2022` (standalone C++ + Python tests only; full Viewer build is separate in `viewer-build-windows.yml`).
- Verified `patches/secondlife-viewer-hybridworld.patch` applies cleanly on `dafb28b207a4c0f96235a3789f289d5c843025a2`.

### [01:52] Phase 2 — Architecture & Thread-Safety Audit Fixes
- **Bug Fixed 1**: `HybridWorldController::pollRemoteSyncStates` read `existing.last_sync_sequence`, which `HybridWorldState::setWorldPose` never updated (always `0`). Added `updateRemoteSyncPose` to persist `last_sync_sequence` and `last_update_ms`.
- **Bug Fixed 2**: `HybridWorldController::stepFrame` left `pkt.timestamp_ms = 0`. Now populates real epoch milliseconds.
- **Bug Fixed 3**: `HybridWorldSyncClient::runSingleSession` called blocking `::connect()` before assigning `mSocket`, risking a hang in `disconnect()`/`~HybridWorldSyncClient()`. Switched to non-blocking `ioctlsocket(FIONBIO)` + `select()` polling `mRunning` every 25ms.
- **Bug Fixed 4**: Provider swap (`setSceneProvider`, `setLocomotionProvider`, `setSyncProvider`) while `Active` now exits Hybrid mode cleanly before replacing the provider.
- **Bug Fixed 5**: Bounded `extractBoolField` in `hybridworld_sync_protocol.cpp` to `[,}]`.

### [01:55] Phase 3 & 4 — Cloud Build Caching, Patch Verification & Stress Tests
- Updated `.github/workflows/viewer-build-windows.yml` with `actions/cache@v4` for `viewer/.autobuild-installables` and `actions/upload-artifact@v4` for configure/build logs.
- Added `scripts/verify_patch.py` and wired it into both `ci.yml` and `viewer-build-windows.yml` (verified 23 referenced `hybridworld/` files and BOM-free patch format).
- Expanded `test_hybridworld.cpp` & `test_cpp_sync_client.cpp` with monotonic sequence rejection, non-zero `timestamp_ms`, provider swap while `Active`, and non-blocking connect cancellation on closed port (`<1500ms`).
- Synced updated `hybridworld/` files back to `J:\sl-hybrid-viewer\indra\newview\hybridworld\`.

### [01:58] Phase 5 — Input Case Normalization, Peer Join Snapshot & Upstream Patch CI Job
- Fixed `HybridWorldInputRouter::handleMovementKey` to normalize lowercase `'w'/'a'/'s'/'d'` via `std::toupper`.
- Reset `mOutgoingSeq = 0` on `exitHybridWorld()` and `onSLDisconnect()` in `HybridWorldController`.
- Added existing-peer state snapshot on `join` in `services/otherlife_sync/server.py` and verified it in `test_two_clients.py`.
- Added `verify-upstream-patch` job to `.github/workflows/ci.yml` to check out `secondlife/viewer@dafb28b207a4c0f96235a3789f289d5c843025a2` and run `verify_patch.py` on every PR.

### [01:54] Verification & Finalization
- GitHub Actions CI (`pull_request` Run `47681843705` and `push` Run `47681839831` on `d2023b6`) passed both `windows-standalone-and-sync` and `verify-upstream-patch`.
- Added `patches/README.md` with step-by-step upstream verification, application, and `ReleaseOS` build instructions.
- Synced and committed clean checkpoints in both `J:\SL-Miniature-Viewer` (`feat/hybrid-viewer-core`) and `J:\sl-hybrid-viewer` (`hybridworld-dev`).

### [02:00] Full Viewer Integration Audit & Cloud PR Build Enablement
- Verified `b981a37` CI passed on both `push` (`47681965736`) and `pull_request` (`47681968509`).
- Audited MSVC precompiled headers (`llviewerprecompiledheaders.h` / `llwin32headers.h`): added `"llviewershadermgr.h"` to `hybridworld_scene.cpp` and guarded `<winsock2.h>` with `#ifndef _WINSOCK2API_` + `llviewerprecompiledheaders.h` in `hybridworld_sync_client.cpp`.
- Enabled `pull_request` trigger on `.github/workflows/viewer-build-windows.yml` for `hybridworld/**` and `patches/**` changes.
- Created `docs/GUI_ACCEPTANCE_CHECKLIST.md` separating automated checks from real GUI Viewer validation.

### [04:28] Cloud Viewer ReleaseOS Build Fixes
- Diagnosed and fixed `ci_47682920012`: `../` relative paths for `indra/newview` headers in `hybridworld_scene.cpp`, `hybridworld_sync_client.cpp`, and `hybridworld_viewer_bridge.cpp`.
- Diagnosed and fixed `ci_47692933384` (only 1 error in entire Viewer compile): `LLSpatialGroup` non-const methods & `LLDrawable*` cast + `bridge->mDrawable != nullptr` in `hybridworld_viewer_bridge.cpp`.
- **Milestone Achieved**: GitHub Actions `SL Hybrid Viewer Full Windows Build (ReleaseOS)` Run `47697792727` (commit `5cc3f7ae9372b6810a62614895725fa113d761e9`) **PASSED**, linking `secondlife-bin.exe` (`logs/ci_47697792727.log`).
- Updated `docs/BUILD_BASELINE.md`, `docs/HYBRID_DEVELOPMENT_STATUS.md`, and `docs/TEST_MATRIX.md`; GUI runtime items remain `NOT TESTED` in `docs/GUI_ACCEPTANCE_CHECKLIST.md`.
