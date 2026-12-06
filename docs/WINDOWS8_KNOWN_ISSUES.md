# WINDOWS8_KNOWN_ISSUES — SL Hybrid Viewer

1. **`SetThreadDescription` Hard Static Import (`indra/llwindow/llwindowwin32.cpp:5810`)**
   - **Symptom**: On Windows 8 / 8.1, launching `secondlife-bin.exe` fails at OS loader initialization with missing entry point `SetThreadDescription` in `KERNEL32.dll`.
   - **Root Cause**: `SetThreadDescription` requires Windows 10 1607+.
   - **Suggested Fix (if Win8 were required)**: Load `SetThreadDescription` dynamically via `GetModuleHandleW(L"kernel32.dll")` + `GetProcAddress` and no-op when `nullptr`.

2. **`SDL3` (`v3.2.24-r1`) & Modern `CEF` / `llwebrtc` Require Windows 10+**
   - **Symptom**: Even if `SetThreadDescription` is wrapped, `SDL3.dll` and `media_plugin_cef.dll` rely on Windows 10+ APIs.
   - **Root Cause**: Upstream `secondlife/viewer` (`autobuild.xml`) upgraded to `SDL3` and modern `CEF`, both of which dropped Windows 7/8/8.1 support.
   - **Recommendation**: Do **not** fork/downgrade `SDL3` or `CEF`; document **Windows 10 / 11 x64** as the minimum supported OS.

3. **No Windows 8 Test Host & Unpackaged CI Binary**
   - **Symptom**: M1–M4 could not be executed on Windows 8.
   - **Suggested Fix**: Add an artifact upload step for the packaged `Release/` Viewer output in `.github/workflows/viewer-build-windows.yml` if future real-machine Windows 10/11 GUI testing is desired.
