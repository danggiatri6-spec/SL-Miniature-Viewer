# SL Hybrid World Viewer

> **项目转型说明**：本仓库原规划为 SL-Miniature-Viewer（微缩渲染方案），现已正式冻结原有微缩方向（历史文档保留于 Git 记录中），全面转向 **SL Hybrid World Viewer**。在阶段一至阶段二技术验证完成前，暂不重命名仓库。

## 项目定位

**保留 Second Life 的人物与社交生态，用自研 3D 世界接管地图、光照、物理与多人玩法。**

本项目计划在开源 Second Life Viewer 内部构建表现层适配与场景替换机制，让玩家在继续使用 SL 账号、好友关系、Bento 骨骼、Mesh 服装与受支持动画能力的同时，进入新的独立 3D 世界体验。Otherlife 是面向用户的过渡产品方向；UVW 是面向 2030 年及以后的长期虚拟世界技术平台。两者不是同一个项目，也不能把产品路线与引擎路线混为一谈。

本项目目前处于源码调查与可行性验证阶段。文档中的类名、函数名和渲染池名称均须以选定的上游源码版本核实，不代表已经存在可用的扩展接口。

### 三个系统的长期关系

| 系统 | 定位 | 本仓库中的关系 |
|---|---|---|
| **Second Life** | 现有虚拟生活与成熟社交/创作者生态 | 提供原生登录、会话、身份、Avatar 和受支持的社交能力 |
| **Otherlife** | 连接 SL 与下一代虚拟世界体验的过渡产品 | 本项目的近期产品接入与体验方向；必须逐步具备独立账号、社交和运营能力 |
| **UVW** | 面向 2030 年的下一代虚拟世界技术平台 | 长期可复用的 Runtime 技术底座；不应被 SL 的内部结构或 Otherlife 的短期需求绑架 |

**Otherlife 是产品，UVW 是长期技术平台。** Otherlife 可以逐步采用成熟的 UVW 模块，但 UVW 不应成为只服务 Otherlife 的专用引擎。Otherlife 也不能永久依赖 SL 登录或 SL Viewer 才能运行。

## 仓库目录结构（代码与上游补丁分离）

- `hybridworld/` — 可插拔底层基础设施模块（`IWorldSceneProvider`、`ILocomotionProvider`、`ISyncProvider`、`HybridWorldController`、`HybridWorldState`、`HybridWorldRenderAdapter`、`HybridWorldPresentationAdapter`、`HybridWorldInputRouter`、`HybridWorldSyncProtocol`、`HybridWorldSyncClient` 及 CMake 独立单元测试）
- `patches/` — 针对官方 `secondlife/viewer`（固定基线 `dafb28b207a4c0f96235a3789f289d5c843025a2`）的最小化渲染与输入 Hook 补丁（`secondlife-viewer-hybridworld.patch`）
- `services/otherlife_sync/` — 实验性本地 WebSocket 状态同步服务端与双客户端自动化测试
- `docs/` — 源码调研、构建基线、开发状态与测试矩阵
- `.github/workflows/ci.yml` — Windows 自动化 C++ 核心测试与双端同步 CI

> **方向说明**：当前聚焦于 **SL Hybrid Viewer 底层兼容与可插拔扩展能力**（保留 SL 原生 Avatar/社交与安全回退），不将特定产品（如 Otherlife）、房间式空间、glTF 唯一格式或最终物理规则提前写死。

### 文档导航（单一事实来源）当前完整产品/技术基线以 [核心规划总纲](docs/CORE_DEVELOPMENT_BLUEPRINT.md) 为准。

---

## 核心职责边界

| 能力模块 | 归属系统 | 说明 |
| :--- | :--- | :--- |
| **身份与社交（现阶段）** | SL 原生 | 登录认证、UUID、好友列表、IM 私聊、群组及原生背包能力 |
| **身份与社交（长期）** | Otherlife | 建立独立账号、好友关系、社交和活动服务；SL UUID 只能作为用户授权的外部关联标识 |
| **角色与穿搭（过渡阶段）** | SL 原生 + SL Adapter | 身体、Bento 骨骼、Mesh 头/衣/发/鞋、附件、BoM 烘焙、HUD、经验证的原生动画 |
| **角色标准（长期）** | UVW | 独立 Canonical Avatar、骨架、Morph、服装和资产标准 |
| **3D 世界场景** | Otherlife 产品 / UVW Runtime | Otherlife 定义用户体验；具体场景运行能力由可替换的 Runtime 提供 |
| **移动与物理** | 世界 Runtime | 由当前阶段经过验证的运行时提供；长期逐步采用 UVW 的通用能力 |
| **多人状态同步** | 产品服务 / 世界 Runtime | SL 会话、Otherlife 服务和 UVW 世界同步保持清晰边界 |

上述边界是目标架构，不意味着所有接口已经实现。必须通过源码调查、可运行原型和双客户端测试逐项验证。

---

## 工程红线与合规约束

1. **不导出或中转未获授权的 SL 资产**：项目不得自行提取、复制、持久化、上传或转发创作者的 Mesh、贴图、骨骼、动画或声音文件。SL 资产仅在符合平台规则与资产权限的 SL Viewer 会话中使用。上游 Viewer 自身的缓存机制不由本项目擅自改变；必须遵守其现行规则和许可要求。
2. **不篡改 SL 服务端权威状态**：禁止伪造网络包或绕过 SL 服务端逻辑。SL 锚点位置、必要的网络心跳（包括适用的 AgentUpdate 流程）与资产更新循环必须保持有效；具体消息行为以源码和运行测试为准。
3. **可恢复回退**：任何异常状态或手动关闭里世界开关时，都必须能够恢复 SL 原生世界渲染与控制。不得未经测试宣称“100% 无损”或“原子级瞬时回退”；验收须覆盖资源释放、显存、相机、渲染状态和会话状态。
4. **核心业务解耦**：Otherlife 的账号、社交、活动、内容和世界数据应由其独立服务管理；UVW 提供通用技术能力，不内置某个产品的专属业务逻辑。
5. **跨项目接口稳定**：SL Adapter、Otherlife 产品服务和 UVW Runtime 通过明确、版本化的接口协作；不得复制源码或把临时内部结构固化为长期依赖。
6. **遵守上游许可与平台政策**：修改版 Viewer 的分发、商标、资产使用和第三方 Viewer 政策须在发布前核对当时有效的官方规则及许可义务。

---

## MVP 开发路线图

- [ ] **M0：源码调研** — 固定上游 commit，核实渲染池、附件归属、glTF 场景接入、坐标/剔除路径和构建环境，更新 `docs/SOURCE_INVESTIGATION.md`。
- [ ] **M0.5：纯净基线编译** — 在 Windows 本机构建未修改的官方 Viewer，启动并正常登录 SL，保存可复现日志。
- [ ] **M1：单机世界替换** — 在客户端渲染阶段隐藏 SL 地形/水面/天空/普通世界物体，尽可能完整保留 SL Avatar（含 Mesh 衣服、头发、附件与 HUD），在场景中渲染本地 glTF 环境，并验证可恢复切回 SL。
- [ ] **M2：双坐标验证** — 保持 SL 服务端权威位置独立，仅通过独立 World Transform 驱动本地表现位置，验证不拉回、不脱节、相机与 HUD 正常。
- [ ] **M3：本地移动与物理** — 实现本地角色控制器（走、跑、跳、坡面与碰撞）；确认换装、背包和 IM 等 SL 原生功能正常后，再评估物理实现方案。
- [ ] **M4：双人同屏验证** — 两个 SL 账号驻留同一锚点会话空间，通过独立同步服务实现里世界实时同屏走动、动作状态同步与断线降级。

## 当前开发原则

先验证完整 Avatar 的渲染和双坐标边界，再开发物理与多人玩法。不得把同一 Region 等同于无限网络可见范围；锚点空间、Avatar 更新距离、人数限制及服务端行为必须实测。第一阶段不实现经济系统、任务系统或资产迁移。

**长期原则：本仓库负责 SL 接入与过渡验证；Otherlife 负责用户产品及独立成长；UVW 负责面向 2030 年的通用世界技术平台。**
