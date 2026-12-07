# GUI_ACCEPTANCE_CHECKLIST — SL Hybrid Viewer (PC)

> **Status**: **PARTIAL (Windows 10 Runtime & Login Verified for G01–G03; G04–G08 NOT TESTED)**.  
> Tested on Windows 10 (`10.0.19041`, x64, `NVIDIA GeForce GTX 970`, Driver `566.36`) using cloud-built `ReleaseOS` artifact `sl-hybrid-viewer-win64-release` (Run `47725549272`, commit `5d27797`).  
> Automated C++ unit tests and standalone sync tests do **not** satisfy any item below.

| ID | Category | Verification Steps | Expected Result | Status |
|---|---|---|---|---|
| G01 | Viewer Launch | Launch `SecondLifeViewer.exe` on Windows 10/11 | Clean startup, login screen renders, no crash/assert | **PASS WITH `--noprobe`** (First launch without `--noprobe` exited after `Device context retrieved.` during cache purge; `--noprobe` initialized GL `4.6.0`, SDL `3.2.24`, CEF `1.1.412`, and reached `STATE_LOGIN_WAIT`) |
| G02 | Native SL Login | Log into Second Life with valid account (`fashiona resident`) | Region loads, Terrain/Water/Sky/Objects render normally | **PASS (Windows 10)** (Authenticated via `login.agni.lindenlab.com`, entered `Falcaria`, received `ProcessAgentMovementComplete`, enabled neighbor `995:1023`, synced inventory) |
| G03 | Native Avatar & Attachments | Inspect self & nearby avatars (Mesh body/head, Bento face/hands, hair, rigged/unrigged clothes, shoes, alpha mask, Animesh, HUD, name tags, shadows) | All native components render and animate normally | **PARTIAL (Log-Verified)** (Avatar shaders & COF v1 appearance/wearables loaded in `SecondLife.log`; interactive visual inspection not performed) |
| G04 | Native Input & Camera | Walk/run/fly/sit, chat input, camera orbit, teleport, region crossing | Standard SL behavior unaffected when experimental mode is Disabled | **NOT TESTED** |
| G05 | Experimental Mode Enter | Toggle experimental Hybrid mode & load `test_room.gltf` | SL Terrain/Water/Sky/World objects hidden; local glTF scene renders; Avatar, all attachments, and HUD remain visible | **NOT TESTED** |
| G06 | Dual-Coordinate & Locomotion | Move locally in experimental mode; verify SL anchor untouched | Avatar + attachments + camera + name tag move smoothly in local scene; no rubber-banding; chat focus blocks movement | **NOT TESTED** |
| G07 | Experimental Mode Exit & Fallback | Exit mode manually / via Teleport / Region crossing / Disconnect | Native SL Terrain/Water/Sky/Objects, camera, and input restore cleanly with no GPU leak or crash | **NOT TESTED** |
| G08 | Multi-Client Sync | Launch 2 GUI Viewer instances connected to localhost sync server | Both GUI Viewers see each other's position/rotation/motion state; disconnect removes peer cleanly | **NOT TESTED** |
