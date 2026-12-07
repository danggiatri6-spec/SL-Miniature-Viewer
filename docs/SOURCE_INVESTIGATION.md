# SOURCE_INVESTIGATION — PC Hybrid Viewer Baseline

> Status: **M0 source inspection in progress; build and runtime verification blocked in this execution environment.**
>
> Inspection date: 2026-12-07  
> Upstream: https://github.com/secondlife/viewer  
> Inspected upstream commit: `dafb28b207a4c0f96235a3789f289d5c843025a2`  
> Commit subject: `Add per-axis response curve option to Game Control preferences (#6792)`  
> Upstream license: GNU LGPL 2.1 (repository `LICENSE`).

## 1. Scope and evidence rules

This report records facts read from the exact upstream commit above. File paths and line numbers refer only to that commit. Source inspection is not equivalent to a successful Windows build or an in-world runtime test.

The current `SL-Miniature-Viewer` repository is a specification repository, not a Viewer source fork. Its current tree contains only `README.md` and documentation. No C++ Viewer implementation exists in this repository.

A shallow clone was attempted in the available execution container, but outbound DNS/network access to github.com is unavailable. The upstream source was therefore inspected through GitHub's repository/tree/file APIs. This environment cannot inspect the user's local Windows worktree, local uncommitted changes, installed SDKs, available disk space, or run the Viewer.

## 2. Fixed upstream baseline

- Repository: `secondlife/viewer`
- Commit: `dafb28b207a4c0f96235a3789f289d5c843025a2`
- Commit date: 2026-12-04
- Repository language: C++
- Repository license metadata: LGPL-2.1
- Relevant source files and blob SHAs:

| File | Blob SHA |
|---|---|
| `indra/newview/llviewerdisplay.cpp` | `f48e1402877bef64d9017626f143db4a926e7952` |
| `indra/newview/pipeline.h` | `c051306385e715775318438b1a16e1f21c5ee4c2` |
| `indra/newview/pipeline.cpp` | `0992c71f84c50169125f51b12de93eeff419b90b` |
| `indra/newview/llvoavatar.h` | `8bcb9967af3810146e9798ab6307bd1f4856c9ef` |
| `indra/newview/llvoavatar.cpp` | `5a2dd7cc168aadf1b16d6835a1305a4c2c706380` |
| `indra/newview/llviewerobject.h` | `fe0999aa1c2751b8b2cc2eee82fce4e92acce7b4` |
| `indra/newview/llviewerobject.cpp` | `9ec2558c545b91489f250c8bd71e898dace37b43` |
| `indra/newview/llviewerinput.cpp` | `5ab14dc7af8c55af0b7a81d878a7c86b9d1c4979` |
| `indra/newview/gltfscenemanager.h` | `853bca59d0da4b33c96462cc0f78b01455878aea` |
| `indra/newview/gltfscenemanager.cpp` | `ac452b38a0bb6c7dfb1bfe8314a66a63029e09f8` |
| `indra/newview/gltf/README.md` | `a2d43be1d61438a1c01de39fd5c5d76e20672a90` |
| `indra/newview/CMakeLists.txt` | `77291ef672f7537b96e14047bcbc0ae8aac51ae1` |

## 3. Render pipeline findings

### 3.1 Main scene render entry

- `indra/newview/llviewerdisplay.cpp:413` — `display(bool rebuild, F32 zoom_factor, int subfield, bool for_snapshot)` is the main display/render entry.
- `indra/newview/llviewerdisplay.cpp:1007` — depth pre-pass explicitly calls `gPipeline.renderObjects(...)` for selected render pass types.
- `indra/newview/llviewerdisplay.cpp:1015` — main deferred geometry path calls `gPipeline.renderGeomDeferred(*LLViewerCamera::getInstance(), true)`.
- `indra/newview/llviewerdisplay.cpp:1250` — another display path invokes `renderGeomDeferred`, followed by deferred lighting at the nearby lines.
- `indra/newview/pipeline.cpp:4007` — implementation of `LLPipeline::renderGeomDeferred`.
- `indra/newview/pipeline.cpp:6838` — `LLPipeline::renderObjects` is a distinct render entry for a render type.

**Implication:** the reliable integration point is not a single generic draw call. The viewer has a staged pipeline with deferred geometry, lighting, post-deferred work, HUD rendering, and other passes. A scene insertion must be designed against the complete frame sequence and its render targets/depth conventions.

### 3.2 Render-type masks exist, but are not a complete semantic object filter

- `indra/newview/pipeline.h:493-508` defines render types including SKY, WL_SKY, TERRAIN, AVATAR, CONTROL_AV, WATEREXCLUSION, VOIDWATER, WATER and GLTF_PBR.
- `indra/newview/pipeline.h:579+` defines additional render types including HUD, VOLUME, PARTICLES and CLOUDS.
- `indra/newview/pipeline.h:410-416` exposes push/pop render-type masks and toggle operations.
- `indra/newview/pipeline.cpp:6306` implements `LLPipeline::toggleRenderType`; it mutates the global pipeline render-type enable array.
- `indra/newview/pipeline.cpp:11257` implements `pushRenderTypeMask`.

**Implication:** render masks are a real mechanism for selectively enabling/disabling render pools. However, they classify draw pools/render types, not product-level semantic ownership such as “all ordinary SL world objects but never an avatar's rigged clothes or attached objects.” A blanket mask change is unsafe until the actual draw-pool membership of each required object class is proven. In particular, GLTF PBR has separate render types and must be audited independently.

### 3.3 HUD has a separate camera and render phase

- `indra/newview/llviewerdisplay.cpp:132` declares `render_hud_attachments()`.
- `indra/newview/llviewerdisplay.cpp:1258+` sets up a HUD camera and HUD matrices.
- The HUD path pushes a render-type mask, disables all render types, then enables HUD and HUD particle types before culling/sorting/rendering HUD content.

**Implication:** HUD must remain outside the world-space presentation transform. The separate HUD camera and render mask are strong evidence that a world-space Avatar transform must not be indiscriminately applied to HUD attachments.

## 4. Avatar and attachment findings

- `indra/newview/llvoavatar.h:87+` declares `LLVOAvatar` as deriving from both `LLAvatarAppearance` and `LLViewerObject`.
- `indra/newview/llvoavatar.h:163` declares `updateSpatialExtents`.
- `indra/newview/llvoavatar.h:278` declares `updateCharacter(LLAgent &agent)`.
- `indra/newview/llvoavatar.cpp:2852` begins `LLVOAvatar::idleUpdate`.
- `indra/newview/llvoavatar.cpp:2960+` shows the Avatar's drawable movement update path.
- `indra/newview/llvoavatar.cpp:3018+` stores the animated root position from `mRoot->getWorldPosition()` and calls `updateCharacter(agent)`.
- `indra/newview/llvoavatar.cpp:1367` implements `LLVOAvatar::updateSpatialExtents`, deriving spatial bounds from animated extents/pelvis state and drawable state.
- `indra/newview/llvoavatar.cpp:4063` includes a teleport-related root update using `mRoot->setWorldPosition(getPositionAgent())`.

**Implication:** Avatar rendering is not just a static root drawable. Animation updates, joint world transforms, spatial extents, impostor offsets, name-tag placement and drawable updates are intertwined. A presentation adapter cannot safely be implemented as a one-time root offset without checking update order and the full joint/attachment hierarchy.

## 5. Authoritative transform findings

- `indra/newview/llviewerobject.h:332` declares `getPositionAgent()`.
- `indra/newview/llviewerobject.h:360` declares `setPositionAgent(...)`.
- `indra/newview/llviewerobject.cpp:5032` implements `LLViewerObject::setPositionAgent`; it converts agent-space position to region-space and delegates to `setPositionRegion`.
- `indra/newview/llviewerobject.cpp:6561` implements `LLViewerObject::updateDrawable`; when the object is marked moved, it schedules drawable movement through `gPipeline.markMoved`.

**Implication:** `setPositionAgent` is part of the existing Viewer object-position state path, not a safe presentation-only setter. The Otherlife presentation transform must be stored separately and consumed at a proven render/scene-transform boundary. It must not write Otherlife coordinates back through `setPositionAgent` or `setPositionRegion`.

## 6. glTF findings — important limitation

- `indra/newview/gltf/README.md` says the implementation is currently in prototype stage and explicitly lists missing functionality (including blend shapes and multiple texture coordinates at the time of this commit's README).
- `indra/newview/gltfscenemanager.h:44-45` exposes `load()` and `load(filename)`.
- `indra/newview/gltfscenemanager.cpp:318` implements `GLTFSceneManager::load(filename)`.
- That loader attaches the loaded `Asset` to the currently selected `LLViewerObject` (the comment says it is attached to the selected object or avatar); it does not establish a general independent world-scene manager.
- `indra/newview/gltfscenemanager.cpp:352-357` exposes opaque/alpha rendering entry points.
- `indra/newview/gltfscenemanager.cpp:478` updates assets already held by its object collection.
- `indra/newview/gltfscenemanager.cpp:578-638` renders assets by traversing their scene graph and applying the owning object's `getGLTFAssetToAgentTransform()`.
- `indra/newview/CMakeLists.txt:86+` includes `gltfscenemanager.cpp` and the glTF implementation sources in the Viewer target.

**Conclusion:** existing glTF PBR/material and asset rendering support is not evidence that the Viewer already has a general-purpose, independently owned local glTF world loader. The current scene manager is object/asset-attached. M1 needs a dedicated, lifecycle-managed scene owner or a carefully extended scene manager, plus explicit local file/resource lifetime and render integration.

## 7. Input findings

- `indra/newview/llviewerinput.cpp:1274` implements `LLViewerInput::handleKey`.
- `indra/newview/llviewerinput.cpp:1312` implements key-up forwarding to the Viewer window.
- `indra/newview/llviewerinput.cpp:2029` implements `LLViewerInput::handleMouse`.
- `indra/newview/llviewerinput.cpp:1878+` and `2139+` contain key and mouse binding scans.

**Implication:** Otherlife input must integrate with the existing UI/focus/binding routing, not poll raw keys independently. Chat text fields, menus, mouse capture, focus loss and key-up cleanup require explicit precedence and release semantics.

## 8. Initial architecture decision

The source evidence supports the following design direction, but does not yet prove runtime correctness:

1. Add an isolated Hybrid World controller with explicit states (Disabled, Entering, Active, Exiting, Failed) and deterministic cleanup.
2. Keep SL network/session/agent update and authoritative transforms untouched.
3. Store Otherlife world pose in a separate presentation component; do not call SL position setters for local locomotion.
4. Use object-aware filtering only after tracing draw-pool ownership for ordinary prims, terrain, water, sky/clouds, avatar body, rigged wearables, attachments, particles and GLTF.
5. Render the independent Otherlife scene in a defined world render phase with depth/lighting conventions explicitly managed; do not attach the whole scene to the user's avatar or an arbitrary selected prim.
6. Keep HUD rendering in its existing screen-space path.
7. Route local input through a dedicated mode-aware layer that respects UI focus and always releases held input on focus loss/exit.
8. Add networking only after local presentation transforms and the server-authoritative Otherlife session protocol have been separated and tested.

## 9. Unverified / NOT FOUND in this inspection

The following are **not yet established** and must not be described as implemented:

- A complete object ownership classifier that can hide all SL world content while preserving every avatar attachment and effect.
- A safe single hook that moves the full Avatar, Bento skeleton, rigged clothes, non-rigged attachments, name tags, shadows, camera and picking consistently.
- A general independent local GLB/glTF world-scene lifecycle integrated into the main frame pipeline.
- A proven method to preserve all existing SL rendering features while replacing terrain, water, sky/EEP and ordinary world geometry.
- A working dual-transform implementation.
- A local Otherlife movement/physics controller.
- An Otherlife multiplayer server or versioned state-sync protocol.
- A successful Windows build, runtime launch, SL login, in-world visual verification or two-client test.

## 10. Build and execution status

The upstream README points to the official Windows build guide:
https://wiki.secondlife.com/wiki/Build_the_Viewer_on_Windows

The repository also contains `autobuild.xml`, `build.sh`, `indra/newview/CMakeLists.txt` and GitHub Actions build workflows. A local Windows build cannot be run from this hosted execution environment.

A clone attempt from this environment failed because DNS/network access to github.com is unavailable. No source checkout was created and no build was attempted. The user's Windows machine and Antigravity workspace are not accessible from this session.

**M0 status: partial.** Source baseline and key call paths have been inspected. Local toolchain inventory, reproducible Windows configure/build, and runtime verification remain blocked until the source worktree is available in an execution environment with the required network and build tools.


---

## 11. Current Hybrid Viewer fork audit — Otherlife scene-only scope (2026-12-08)

> Fork inspected: [danggiatri6-spec/sl-hybrid-viewer](https://github.com/danggiatri6-spec/sl-hybrid-viewer), branch `hybridworld-dev`, HEAD `de60d28c3cd2901ede95d6d7cf31c6ca5e4c8fa9`. This is repository-source inspection only; it does not prove a successful local build or runtime test.

### 11.1 Already present in the fork

| Capability | Source evidence | Current assessment |
|---|---|---|
| Scene provider abstraction | `hybridworld_interfaces.h`, `IWorldSceneProvider` | Present |
| Local GLB/glTF load | `hybridworld_scene.cpp:235-308` | Loads a local file path through `LL::GLTF::Asset::load`; no scene-package manifest or remote provider resolution yet |
| Scene render integration | `pipeline.cpp:4162-4167`, `4251-4259` | Opaque and alpha scene passes are called from the Viewer pipeline |
| SL world filtering | `pipeline.cpp:2545-2553`, `3671-3678`; `hybridworld_viewer_bridge.cpp` | Several filtering hooks exist; classification and all render paths still require runtime coverage |
| Avatar presentation offset | `llvoavatar.cpp:3025-3083` | Stores a separate presentation offset and removes the previous offset before sampling SL pose |
| Input isolation | `llviewerinput.cpp:1310-1337`; `llappviewer.cpp:5583-5615` | Hybrid movement routing and native Agent movement suppression are wired in inspected paths |
| Mode activation/lifecycle | `llappviewer.cpp:5837-5962` | `HybridWorldEnabled` and `HybridWorldScenePath` settings activate the controller; the idle loop calls `stepFrame` |
| Teleport/disconnect cleanup | `llagent.cpp:1033-1044`; `llappviewer.cpp:2001` | Explicit exit hooks exist |
| Local character controller | `hybridworld_character_controller.cpp` | Basic kinematic walk/run/jump/fly and AABB collision implementation exists |
| Optional multiplayer sync | `hybridworld_sync_client.cpp`, controller and settings | Exists as an optional path; it is not required for the scene-only single-user MVP |

### 11.2 Confirmed gaps against the new scene-provider decision

1. **Scene content contract is still a raw file path.** The current loader accepts a local `.gltf/.glb` file. It does not resolve an Otherlife scene ID, validate a versioned scene manifest, verify package hashes, or resolve dependencies.
2. **Scene collision is not derived from the loaded scene.** The character controller accepts manually supplied AABB colliders, but the GLTF load path does not extract or bind collision geometry/terrain data. The current default ground-height fallback is not a real scene collision solution.
3. **Scene provider and runtime are still bundled in one default implementation.** The interface is pluggable, which is good, but the production path currently defaults to `HybridWorldScene` and local file loading. The Otherlife provider should eventually resolve authorized scene packages; UVW/Viewer should own runtime interpretation.
4. **The current scene is anchored to the SL Agent position.** Rendering translates the scene by `gAgent.getPositionAgent()` in `hybridworld_scene.cpp:346-352` and registered-object rendering at `473-480`. This can be a useful local anchor, but it must be explicit in the scene-origin contract and tested against SL anchor drift/teleport/region transitions.
5. **Scene alpha/material behavior needs visual verification.** The scene renderer has a separate alpha pass and GLTF shader fallback. Transparency, PBR lighting, shadows, reflections, tone mapping, and depth ordering have not been runtime-verified.
6. **No scene-only product boundary is enforced by code.** The controller still contains optional sync and scene-owned authoring-object APIs. These can remain as future capabilities, but the first MVP must not require a second account, Avatar, inventory, social service, economy, or world simulation server.

### 11.3 Recommended next implementation slice

Do not start by adding another backend or OpenSim. Keep the current local scene path as the prototype input and complete this vertical slice:

- Use one self-owned or explicitly licensed GLB test scene.
- Define a small versioned scene manifest (scene ID, version, GLB path/hash, coordinate system, origin/spawn, bounds, collision asset reference, license/source metadata).
- Load and validate the manifest before loading the GLB; reject path traversal, unsupported schemes, oversized files and hash mismatches.
- Add a scene-collision asset path and bind its validated collision primitives to `HybridWorldCharacterController`; do not pretend render meshes automatically provide safe collision.
- Verify the SL anchor remains unchanged while scene movement updates only the scene/presentation transform.
- Run repeated enter/exit, invalid package, missing dependency, focus loss, teleport and disconnect tests.
- Keep multiplayer sync disabled for this milestone.

### 11.4 Verification status

- Source-level integration points above were read from the named fork branch and file paths.
- No Windows configure/build, SL login, visual inspection, GPU validation or real two-account test was performed in this execution.
- Therefore the existing implementation is **source-present, runtime-unverified**. It must not be reported as a working MVP until the user's Windows build and in-world test evidence is supplied.
