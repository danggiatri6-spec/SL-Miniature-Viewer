# WINDOWS8_COMPATIBILITY_REPORT — SL Hybrid Viewer

> **Audit Date**: 2026-12-07  
> **Repository**: `danggiatri6-spec/SL-Miniature-Viewer`  
> **Branch**: `feat/hybrid-viewer-core`  
> **Upstream Viewer Baseline**: `secondlife/viewer@dafb28b207a4c0f96235a3789f289d5c843025a2`  
> **Latest Cloud `ReleaseOS` Build Proof**: Run `47697792727` (`5cc3f7ae9372b6810a62614895725fa113d761e9`, `windows-2022`)

---

## 1. Execution Environment Reality (M0)

- **Actual Host OS**: `Microsoft Windows 10 专业版` (`10.0.19041`, 64-bit) — **no Windows 8 / 8.1 physical machine or VM (Hyper-V / VirtualBox / VMware / QEMU) is present on this host.**
- **Host Hardware**:
  - CPU: `Intel(R) Core(TM) i7-6700 CPU @ 3.40GHz` (4 cores / 8 logical processors)
  - RAM: `15.94 GB`
  - GPU: `NVIDIA GeForce GTX 970` (Driver `32.0.15.6636`)
  - VC++ Runtime (x64): `14.44` installed
- **Build Artifact Availability**: GitHub Actions Run `47697792727` compiled and linked `secondlife-bin.exe` on `windows-2022`, but only uploaded `viewer-windows-build-logs` (`14,867` bytes), not the `Release/` binary package.

---

## 2. M0 Static Win8 API & Dependency Audit

| Component | Location | Finding | Windows 8 Impact |
|---|---|---|---|
| `LLWindowWin32::LLWindowWin32Thread` | `indra/llwindow/llwindowwin32.cpp:5810` | Calls `SetThreadDescription(GetCurrentThread(), L"LLWindowWin32 Thread")` directly (static import) | **FAIL / BLOCKER**: `SetThreadDescription` was introduced in Windows 10 1607; Windows 8 loader will reject `secondlife-bin.exe` at startup |
| `SDL3` (`3.2.24-r1`) | `autobuild.xml:10-24` | Official upstream `3p-sdl3` prebuilt dependency | **HIGH RISK / BLOCKER**: SDL3 officially requires Windows 10+ |
| `media_plugin_cef` / `llwebrtc` | `autobuild.xml` | Modern Chromium/CEF & WebRTC dependencies | **HIGH RISK**: Modern CEF/Chromium dropped Windows 7/8/8.1 support |
| `hybridworld/` C++20 + WinSock2 | `hybridworld/hybridworld_sync_client.cpp` | Uses standard C++20 STL + `ws2_32.dll` (`WSAStartup`, `getaddrinfo`, `ioctlsocket`, `select`, `send`, `recv`) | **COMPATIBLE**: No Windows 10-only APIs used in `hybridworld/` |

---

## 3. M0–M4 Test Results

| Phase | Status | Evidence & Reason |
|---|---|---|
| **M0 (Win8 Env & API Audit)** | **PARTIAL** | Host is Windows 10 (no Win8 VM/hardware); static source audit completed and confirmed `SetThreadDescription` + `SDL3` Win10+ blockers |
| **M1 (Viewer Launch on Win8)** | **BLOCKED** | No Windows 8 environment available; Run `47697792727` did not archive `secondlife-bin.exe` binary; static audit predicts loader failure on `SetThreadDescription` |
| **M2 (SL Login with `resident`)** | **NOT TESTED** | Blocked on M1 (no Windows 8 runtime / no interactive credential session) |
| **M3 (HybridWorld Live Integration)** | **NOT IMPLEMENTED / NOT TESTED** | Core modules and hooks compile/link cleanly into `secondlife-bin.exe` in cloud CI and pass standalone unit tests, but live GUI toggle/in-world integration was not executed on Windows 8 |
| **M4 (Stability & Performance on Win8)** | **NOT TESTED** | Blocked on M1/M2 |

---

## 4. Direct Answers to Acceptance Questions

1. **Can Windows 8 launch the current Viewer?**  
   **Not verified on real hardware (`BLOCKED`)**, and **predicted FAIL** due to static import of `SetThreadDescription` (`llwindowwin32.cpp:5810`) and `SDL3` (`3.2.24-r1`).
2. **Can it log in to Second Life?**  
   **NOT TESTED** (blocked on M1).
3. **Can it load 3D scenes normally?**  
   **NOT TESTED** (blocked on M1/M2).
4. **Is HybridWorld actually running in the live Viewer?**  
   **NOT TESTED** in GUI runtime (only compiled/linked in `ReleaseOS` cloud CI and tested standalone).
5. **Is a dedicated Windows 8 compatibility patch needed?**  
   **Yes**, if Windows 8 were ever targeted (at minimum dynamic `GetProcAddress` for `SetThreadDescription` plus replacing `SDL3`/`CEF` with older forks).
6. **Is formal Windows 8 support recommended?**  
   **No.** Windows 8/8.1 are end-of-life (2016/2023) and upstream `secondlife/viewer` (`SDL3`, `CEF`, `SetThreadDescription`) targets **Windows 10/11 (x64)**. Formal support should remain **Windows 10 / 11 x64 only**.
