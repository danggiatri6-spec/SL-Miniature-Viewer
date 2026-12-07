# BUILD_BASELINE — SL Hybrid Viewer (Windows ReleaseOS)

> **Cloud CI Build (`windows-2022`)**: **PASS** (Run `47697792727`, commit `5cc3f7ae9372b6810a62614895725fa113d761e9`)  
> **Local Machine Build (`J:\sl-hybrid-viewer`)**: **BLOCKED** (VS2022 missing MSVC v143 + MSBuild; UAC elevation required)  
> **Upstream Commit**: `dafb28b207a4c0f96235a3789f289d5c843025a2`

## 1. Cloud ReleaseOS Build Proof (GitHub Actions `windows-2022`)

- **Workflow**: `.github/workflows/viewer-build-windows.yml`
- **Run URL**: https://github.com/danggiatri6-spec/SL-Miniature-Viewer/actions/runs/47697792727
- **Log**: `logs/ci_47697792727.log`
- **Steps Verified**:
  1. Checked out `secondlife/viewer@dafb28b207a4c0f96235a3789f289d5c843025a2`, `secondlife/build-variables`, and `secondlife/master-message-template`.
  2. Verified and applied `patches/secondlife-viewer-hybridworld.patch` + copied `hybridworld/` into `indra/newview/hybridworld/`.
  3. Executed `autobuild configure -c ReleaseOS -- -DENABLE_SIGNING:BOOL=FALSE` (exit 0).
  4. Executed `autobuild build -c ReleaseOS --no-configure` (exit 0), linking:
     `D:\a\SL-Miniature-Viewer\SL-Miniature-Viewer\viewer\build-vc170-64\newview\Release\secondlife-bin.exe`

## 2. Local Machine Blocker (`J:\sl-hybrid-viewer`)

- Local VS2022 (`17.12.3` at `F:\Program Files\Microsoft Visual Studio\2022\Professional`) lacks `Microsoft.Component.MSBuild` and `Microsoft.VisualStudio.Component.VC.Tools.x86.x64` (`logs/p1_build_check.log`), and `setup.exe modify --quiet` exited `5007` due to non-elevated shell (`logs/vs_installer_modify.log`).
