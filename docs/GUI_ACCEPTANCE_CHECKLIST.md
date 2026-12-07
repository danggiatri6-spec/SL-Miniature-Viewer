# GUI_ACCEPTANCE_CHECKLIST — SL Hybrid Viewer (PC)

> **Status**: **PARTIAL (Windows 10 Runtime & Login Verified for G01–G04, G07; G05–G06 PARTIAL/FAIL with real bugs identified; G08 NOT TESTED)**.  
> Tested on Windows 10 (`10.0.19041`, x64, `NVIDIA GeForce GTX 970`, Driver `566.36`) using cloud-built `ReleaseOS` artifact `sl-hybrid-viewer-win64-release` (Run `47741874963`, commit `c078bbe`, plus earlier Run `47725549272`, commit `5d27797`).  
> Automated C++ unit tests and standalone sync tests do **not** satisfy any item below.

| ID | Category | Verification Steps | Expected Result | Status |
|---|---|---|---|---|
| G01 | Viewer Launch | Launch `SecondLifeViewer.exe` on Windows 10/11 | Clean startup, login screen renders, no crash/assert | **PASS WITH `--noprobe`** (First launch without `--noprobe` exited after `Device context retrieved.` during cache purge; `--noprobe` initialized GL `4.6.0`, SDL `3.2.24`, CEF `1.1.412`, and reached `STATE_LOGIN_WAIT`) |
| G02 | Native SL Login | Log into Second Life with valid account (`fashiona resident`) | Region loads, Terrain/Water/Sky/Objects render normally | **PASS (Windows 10)** (Authenticated via `login.agni.lindenlab.com`, entered `Falcaria` / `Pyrrhia`, received `ProcessAgentMovementComplete`, synced inventory) |
| G03 | Native Avatar & Attachments | Inspect self & nearby avatars (Mesh body/head, Bento face/hands, hair, rigged/unrigged clothes, shoes, alpha mask, Animesh, HUD, name tags, shadows) | All native components render and animate normally | **PARTIAL (Log-Verified)** (Avatar shaders & COF v1 appearance/wearables loaded in `SecondLife.log`; interactive visual inspection not performed) |
| G04 | Native Input & Camera | Walk/run/fly/sit, chat input, camera orbit, teleport, region crossing | Standard SL behavior unaffected when experimental mode is Disabled | **PASS (Windows 10)** (`c078bbe` native mode verified in `Pyrrhia`: terrain/water/sky rendered, avatar movement & flight worked normally) |
| G05 | Experimental Mode Enter | Toggle experimental Hybrid mode & load `test_room_mesh.gltf` | SL Terrain/Water/Sky/World objects hidden; local glTF scene renders; Avatar, all attachments, and HUD remain visible | **PARTIAL / FAIL (Bugs Found)** (`Entered HybridWorld mode` logged at `05:37:04Z` and SL terrain/water/world objects were hidden; however (1) `LL::GLTF::Buffer::prep` does not support Data URI `.gltf` buffers, (2) local glTF mesh was not visible in frame, and (3) `spawn_pos={0,0,0}` displaced self avatar far away/out of view) |
| G06 | Dual-Coordinate & Locomotion | Move locally in experimental mode; verify SL anchor untouched | Avatar + attachments + camera + name tag move smoothly in local scene; no rubber-banding; chat focus blocks movement | **FAIL (Blocked by G05 Avatar Offset Bug)** (`spawn_pos={0,0,0}` in `llappviewer.cpp` moved `LLVOAvatar` root away from camera so self avatar was invisible/far away during `TRUE` mode) |
| G07 | Experimental Mode Exit & Fallback | Exit mode manually / via Teleport / Region crossing / Disconnect | Native SL Terrain/Water/Sky/Objects, camera, and input restore cleanly with no GPU leak or crash | **PASS (Windows 10)** (Verified 3x `Entered` <-> `Exited HybridWorld mode` cycles in PID `12460` via `HybridWorldEnabled` toggle with no crash, plus `onTeleportOrRegionChange()` on crossing into `Amydria`) |
| G08 | Multi-Client Sync | Launch 2 GUI Viewer instances connected to localhost sync server | Both GUI Viewers see each other's position/rotation/motion state; disconnect removes peer cleanly | **NOT TESTED** (Earlier run logged `Started HybridWorld sync to 127.0.0.1:8765`, but 2-Viewer GUI sync not yet run) |

## HybridWorld Input Regression (Code Updated; Runtime Pending)

The Viewer branch `hybridworld-dev` now contains input-routing changes that are **not yet locally compiled or GUI-verified**:

- HybridWorld consumes W/A/S/D and the arrow keys, preventing the same held key from dispatching the native SL movement binding.
- E and Page Up request jump; Shift requests run.
- Space follows the default SL `stop_moving` behavior and clears the HybridWorld movement state; it is not mapped to jump.
- Window deactivation clears held HybridWorld movement state in case a key-up event is lost.
- UI/chat focus is expected to block HybridWorld movement.

Required runtime checks before marking these items PASS:

1. Hold each movement key and confirm only the HybridWorld avatar moves.
2. Test E, Page Up, Shift, and Space independently.
3. Type W/A/S/D and arrow-key characters in chat/editable UI; the avatar must not move.
4. Hold a movement key, Alt-Tab away, return, and confirm movement has stopped.
5. Exit HybridWorld and confirm native SL controls work normally.

**Evidence rule:** source changes and CI compilation do not count as GUI acceptance. Keep G04–G08 statuses unchanged until the above checks are performed on the target Windows build.
