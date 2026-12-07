# SL Hybrid World Viewer

> **项目转型说明**：本仓库原规划为 SL-Miniature-Viewer（微缩渲染方案），现已冻结微缩方向，全面转向 **SL Hybrid World Viewer**。阶段一至阶段二验证完成前暂不重命名仓库。

## 项目定位

**保留 Second Life 的人物与社交生态，用自研 3D 世界接管地图、光照、物理与多人玩法。**

本项目在开源 Second Life Viewer 中探索表现层适配与场景替换，让玩家在继续使用 SL 账号、好友关系、Bento 骨骼、Mesh 服装与经验证的原生动画能力时，进入新的独立 3D 世界体验。

- **Second Life**：现有身份、会话、Avatar、社交与创作者生态。
- **Otherlife**：面向用户的过渡产品，逐步建立独立账号、社交、房间、内容和运营能力。
- **UVW**：面向 2030 年及以后的通用虚拟世界技术平台，不应被 SL 内部结构或 Otherlife 短期需求绑架。

**Otherlife 是产品，UVW 是平台。** 两者不是同一个项目。本仓库负责 SL Viewer 接入与过渡验证，不负责把完整 Otherlife 服务或 UVW Runtime 全部塞入 Viewer。

本项目仍处于源码调查与可行性验证阶段。文档中的类名、函数名、渲染路径和能力描述均须以选定上游 commit、可复现构建和运行测试核实，不代表接口已经存在或功能已经完成。

## 权威开发文件

按以下顺序阅读：

1. [Otherlife 核心系统架构规范](docs/OTHERLIFE_CORE_ARCHITECTURE_SPEC.md) — 双模客户端、身份绑定、土地权限、跨世界资产、Web/PWA、PC Companion、移动端和合规边界。
2. [核心规划总纲](docs/CORE_DEVELOPMENT_BLUEPRINT.md) — 当前 PC 优先的产品/技术基线和 M0–M4 验收规则。
3. [SL Hybrid Viewer 系统架构](docs/ARCHITECTURE.md) — Viewer 内部的 SL 权威层、Otherlife 表现层、双坐标与渲染过滤。
4. [Otherlife 与 UVW 战略定位](docs/OTHERLIFE_UVW_STRATEGIC_POSITIONING.md) — 产品与长期平台的职责边界。
5. [PC 端 M0–M4 连续执行任务](docs/ANTIGRAVITY_TASK_FULL_PC_M0_M4.md) — 当前实际开发任务。
6. [Otherlife 架构落地与可行性验证任务](docs/ANTIGRAVITY_TASK_OTHERLIFE_ARCHITECTURE.md) — Antigravity 后续审计、接口契约和 PoC 任务。
7. [源码调查报告](docs/SOURCE_INVESTIGATION.md) — 以实际上游源码为依据的证据记录。
8. [Otherlife 客户端性能预算与大型世界渲染规范](docs/OTHERLIFE_CLIENT_PERFORMANCE_BUDGET.md) — 低/中/高设备预算、LOD/流式加载、资源监控和性能验收。

## 后端仓库边界

后端与产品服务的唯一开发仓库为 [InRealm](https://github.com/danggiatri6-spec/inrealm)。此前混写在本仓库规划文档中的账号、世界、权限、社交、资产、经济和实时服务端需求已迁移；本仓库不再实现或维护后端业务。迁移记录见 [INREALM_BACKEND_MIGRATION.md](docs/INREALM_BACKEND_MIGRATION.md)。

## 核心职责边界

| 能力模块 | 归属系统 | 说明 |
| :--- | :--- | :--- |
| 身份与社交（现阶段） | SL 原生 | 登录认证、UUID、好友列表、IM、群组及原生背包能力 |
| 身份与社交（长期） | Otherlife | 独立账号、好友关系、社交和活动服务；SL UUID 仅为用户授权的外部关联标识 |
| 角色与穿搭（过渡阶段） | SL 原生 + SL Adapter | 身体、Bento、Mesh、附件、BoM、HUD 和经验证的原生动画 |
| 角色标准（长期） | UVW | 独立 Canonical Avatar、骨架、Morph、服装和资产标准 |
| 3D 世界场景 | Otherlife 产品 / UVW Runtime | Otherlife 定义体验；Runtime 提供可替换的场景运行能力 |
| 多人状态同步 | Otherlife 服务 / World Runtime | 与 SL 会话网络保持清晰边界 |

## 工程红线

1. **不导出或中转未获授权的 SL 资产**：不得自行提取、复制、持久化、上传或转发创作者 Mesh、贴图、骨骼、动画或声音文件。
2. **不篡改 SL 服务端权威状态**：禁止伪造网络包或绕过 SL 服务端逻辑；SL 会话与必要网络循环须保持有效。
3. **可恢复回退**：任何异常或手动关闭里世界时，都必须恢复 SL 原生世界渲染与控制。不得未经测试宣称 100% 无损或原子级回退。
4. **核心业务解耦**：Otherlife 账号、社交、活动、内容和世界数据由独立服务管理；UVW 提供通用技术能力。
5. **接口稳定**：SL Adapter、Otherlife 服务和 UVW Runtime 通过明确、版本化接口协作。
6. **许可与平台政策**：Viewer 分发、商标、资产使用、第三方 Viewer 政策和开源义务须分别审查。动态库隔离或法币收费均不自动代表合规。

## 当前 PC 开发路线

- [ ] **M0：源码调研** — 固定上游 commit，核实渲染池、附件归属、glTF 场景接入、坐标/剔除路径和构建环境。
- [ ] **M0.5：纯净基线编译** — 在 Windows 本机构建未修改的官方 Viewer，启动并正常登录 SL，保存可复现日志。
- [ ] **M1：单机世界替换** — 隐藏指定 SL 环境内容，保留 Avatar/附件/HUD，在场景中渲染本地 glTF，并验证可恢复切回 SL。
- [ ] **M2：双坐标验证** — 保持 SL 服务端权威位置独立，仅通过表现变换驱动本地显示。
- [ ] **M3：本地移动与物理** — 实现本地角色控制、重力和基础碰撞，验证 SL 原生功能未被破坏。
- [ ] **M4：双人同屏验证** — 两个 PC 客户端通过独立同步服务实现实时状态同步与断线降级。

Web、手机、PC Companion、SL 土地自动化和商业后端属于后续路线，不属于当前 M0–M4 的已完成范围。Dummy Region、真正 Headless、跨端 SL 资产处理、自动 LI 清理等均须先完成可行性与平台政策验证。

## 当前开发原则

先验证完整 Avatar 的渲染和双坐标边界，再开发物理与多人玩法。不得把同一 Region 等同于无限网络可见范围；锚点距离、Avatar 更新、人数限制、土地权限和脚本行为必须实测。第一阶段不实现经济系统、任务系统或资产迁移。

**长期原则：本仓库负责 SL 接入与过渡验证；Otherlife 负责用户产品及独立成长；UVW 负责长期通用世界技术平台。**
