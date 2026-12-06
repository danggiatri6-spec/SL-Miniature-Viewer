# Upstream Second Life Viewer Integration Patch

- **Upstream Repository**: `https://github.com/secondlife/viewer.git`
- **Pinned Baseline Commit**: `dafb28b207a4c0f96235a3789f289d5c843025a2`
- **Patch File**: `patches/secondlife-viewer-hybridworld.patch`

## Modified Upstream Files (9 files, minimal hooks only)
1. `indra/newview/CMakeLists.txt` — registers `hybridworld/` sources and headers
2. `indra/newview/pipeline.cpp` — hides SL terrain/water/sky/world geometry and bypasses anchor culling for active dual-coordinate avatars
3. `indra/newview/lldrawpoolpbropaque.cpp` — renders active `IWorldSceneProvider::renderOpaque()`
4. `indra/newview/lldrawpoolalpha.cpp` — renders active `IWorldSceneProvider::renderAlpha()`
5. `indra/newview/gltfscenemanager.cpp` — filters world glTF objects while preserving avatar-attached glTF assets
6. `indra/newview/llvoavatar.cpp` — snapshots read-only `sl_transform` and applies `presentation_transform` offset
7. `indra/newview/llviewerinput.cpp` — routes movement keys through `HybridWorldInputRouter` when active and UI lacks focus
8. `indra/newview/llagent.cpp` — triggers `onTeleportOrRegionChange()` on region change
9. `indra/newview/llappviewer.cpp` — drives `stepFrame()` in `idle()` and `onSLDisconnect()` in `cleanup()`

## How to Verify & Apply on a Clean Upstream Checkout

```powershell
# 1. Verify patch format and file manifest
python scripts/verify_patch.py --repo-root . --viewer-dir J:\path\to\secondlife-viewer

# 2. Apply patch and copy pluggable hybridworld module
cd J:\path\to\secondlife-viewer
git apply J:\SL-Miniature-Viewer\patches\secondlife-viewer-hybridworld.patch
Copy-Item -Recurse -Force J:\SL-Miniature-Viewer\hybridworld indra\newview\hybridworld

# 3. Configure & build (requires Visual Studio 2022 MSVC v143 + Windows SDK)
autobuild configure -c ReleaseOS -- -DENABLE_SIGNING:BOOL=FALSE
autobuild build -c ReleaseOS --no-configure
```
