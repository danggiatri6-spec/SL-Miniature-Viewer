# SL-Miniature-Viewer 项目备忘录：Otherlife 长期构想

> **文档性质：仅作备忘与未来讨论参考。**
> 本文件记录项目讨论中提出的长期产品与技术构想，不是开发任务书、实施计划、架构冻结决定或功能承诺。
> 不要求 Antigravity 或开发者据此立即编写代码。当前实际开发仍以仓库既有的 PC 端 M0–M4 任务和对应验收为准。
>
> 记录日期：2026-12-07
> 来源：项目讨论中的 Otherlife 核心系统架构设想

## 备忘范围

本备忘录保留以下长期方向，供未来评估：

1. Second Life、Otherlife 与 UVW 的产品/平台关系：Otherlife 是面向用户的过渡产品，UVW 是长期通用技术平台；本仓库继续聚焦 SL Viewer 与过渡体验的探索。
2. 桌面端未来可能采用 Hybrid / Standalone 双入口：前者沿用 SL 原生登录和会话，后者使用独立 Otherlife 身份与自有/授权资产。是否需要 Dummy Region，尚无结论。
3. SL 身份与 Otherlife 身份分离：SL 密码不进入 Otherlife 服务；未来如需绑定，只考虑用户主动授权、可撤销且有审计的验证方式。
4. SL 土地与房间运营构想：公共锚点、临时隐私空间、专属房间和 BYOL（土地自带）模式。微格面积、LI 配额、Pass List、LSL 自动化等均需按实际土地和平台能力验证。
5. 跨世界房间与锚点路由：shared / independent 是可研究的房间策略，不代表跨锚点 TP、Avatar 可见性或快速切换已经可行。
6. Avatar、动画、HUD、AVsitter 和家具兼容：SL 会话内原生表现与 Otherlife 独立端的自有/授权替身、Pose Slot 应分别看待。
7. PC Companion、Web/PWA 与移动端：未来可研究 PC 本地辅助节点、Otherlife 状态同步、WebGPU 和手机原生体验；不预设 SL Viewer 能真正 Headless。
8. 资产、安全与合规：默认不向独立端转发未经授权的 SL 资产；加密、不落盘、压缩或降采样都不能替代授权。
9. 独立运营方向：Otherlife 的身份、社交、房间、原创/授权资产和服务应逐步降低对 SL 可用性的依赖。

## 重要边界

- 本文件不是要求立即实施上述任何功能。
- 不改变、不替代当前 PC M0–M4 的开发顺序和验收标准。
- 不代表 Dummy Region、Standalone 冷启动、土地自动化、LI 自动回收、跨端资产传输、真正 Headless、WebGPU 手机端等已通过技术验证。
- 所有面积、LI、人数、帧率、带宽、时延和时间表均为讨论参数或待测目标，不构成承诺。
- 后续若决定实施，应另行提出明确任务，先做源码/平台调查，再建立 PoC、测试和验收。
- 与当前代码、平台政策或实际测试结果冲突时，以证据为准，并更新本备忘录。

## 详细讨论材料

以下内容作为原始讨论方案留档。它保留了设想、风险提示和待验证事项，不自动转化为开发指令。

---

# Otherlife 核心系统架构规范（原始讨论材料）

> 状态：目标架构 / 待验证决策（Target Architecture, Not Implementation Claims）
> 版本：0.1.0｜日期：2026-12-07
> 适用范围：Otherlife 产品、SL Hybrid Viewer、独立 Web/移动端，以及未来 UVW Runtime 的接口边界。
>
> 本文将产品目标转化为工程约束。未经源码核查、平台政策审查、真实双客户端测试或负载测试的能力，均标记为 PROPOSED / UNVERIFIED，不得写成已实现。

## 1. 核心架构决策

### 1.1 三个系统的关系

| 系统 | 定位 | 权责 |
|---|---|---|
| Second Life（SL） | 现有生态与权威会话 | SL 登录、会话、UUID、好友/IM、Avatar 和 SL 资产权限 |
| Otherlife | 独立用户产品 | Otherlife 账号、社交、房间、权限、活动、内容与商业服务 |
| UVW | 长期通用技术平台 | 可复用 Avatar、Scene/World Runtime、Renderer、Physics、Animation、Networking |

**Otherlife 是产品，UVW 是平台。** Otherlife 必须逐步能在无 SL 会话的情况下运行；UVW 不得把 SL 内部数据结构、资产标识或网络协议固化为核心依赖。

### 1.2 双模客户端

桌面客户端目标采用一个安装包、两个明确的运行入口：

- **Hybrid Mode**：用户主动通过官方 SL 登录链路建立 SL 会话；SL 网络、身份和服务端权威状态由 SL Viewer 原生链路负责。Otherlife 模块只消费被允许的会话/表现信息，并连接 Otherlife 服务。
- **Standalone Mode**：只登录 Otherlife，不连接 SL 登录、Region、UDP 或资产服务；使用 Otherlife 自有或明确获授权的 glTF/VRM 资产与场景。

两种模式可以复用经验证的 Renderer、Scene Runtime、输入和物理模块，但不能假设整个 SL Viewer 可以在没有 SL Agent/Region/资产系统时直接启动。

**Dummy Region 不作为首选架构前提。** 只有源码调查证明 LLViewerRegion、gAgent、资产系统、环境系统、相机和主循环依赖可以安全隔离，并通过 Standalone 冷启动/退出测试后，才可评估本地空壳 Region。优先考虑将独立世界 Runtime 做成 Viewer 外可独立初始化的模块，通过显式接口接入桌面壳层。

### 1.3 逻辑分层

~~~text
Desktop Shell
 ├─ Authentication Router
 │   ├─ SL Native Login Adapter ── Linden Lab services
 │   └─ Otherlife Identity Client ── Otherlife Auth
 ├─ Shared Presentation Runtime
 │   ├─ Scene / Renderer / Camera / Input
 │   ├─ Avatar Presentation Adapter
 │   └─ Physics Adapter (feature-gated)
 ├─ SL Adapter (Hybrid only)
 │   ├─ SL Session lifecycle
 │   ├─ SL authoritative state observer
 │   └─ allowed native UI / interaction bridge
 └─ Otherlife Client
     ├─ Room / Presence / Social
     ├─ Permissions / Entitlements
     └─ versioned sync protocol

Otherlife Services
 ├─ Identity & Account Linking
 ├─ Room / Presence / Permission
 ├─ Asset Catalog (owned/licensed assets only)
 ├─ Signaling / Relay
 └─ Audit / Abuse / Copyright workflow
~~~

SL Adapter 与 Otherlife Client 不得共享 SL 密码、SL 私有缓存或未经授权的 SL 资产字节。

## 2. 身份、认证和绑定

### 2.1 凭据隔离

- Hybrid Mode 的 SL 登录必须沿用 Viewer 官方支持的登录流程。Otherlife 代码、API、日志、崩溃报告和后端不得采集、代理、记录或存储 SL 密码、登录令牌或可重放的认证材料。
- Otherlife 密码只在 Otherlife 身份服务校验；密码使用 Argon2id 等经审查的密码哈希方案，落实唯一盐、参数版本、迁移策略和速率限制。
- OAuth/OIDC（Google、Apple、Discord 等）使用授权码 + PKCE、state/nonce、严格 redirect URI 校验；Passkey 按 WebAuthn/FIDO2 实施。
- 桌面凭据优先使用操作系统凭据库；禁止明文写入配置、日志或崩溃转储。
- SL UUID 不是密码、不是登录凭证，也不能单独证明账号控制权。

### 2.2 SL 无密码身份绑定（PROPOSED）

1. 已登录 Otherlife 的用户请求绑定，服务端生成高熵、短时、一次性 challenge。6 位数字码仅适合短时人工输入，必须有账号/IP/设备维度速率限制、失败锁定和防枚举策略；优先评估更高熵短码或二维码/深链。
2. 用户在受控 SL 锚点终端执行明确的触摸/交互。LSL 仅在有效检测事件中读取触发者 UUID，并将 challenge、终端 ID、时间窗和必要随机数发送到 Otherlife 验证端点。
3. 后端原子消费 challenge，检查有效期、一次性、速率、终端注册状态和重放；绑定记录须由用户在 Otherlife 确认。
4. 保存 OtherlifeUserId ↔ SLAvatarUUID 关联、授权时间、撤销时间和审计记录；提供用户自助解除绑定。

**安全边界**：LSL 终端的对象所有权、脚本权限、HTTP 请求来源和事件上下文都需实测。不得只因请求携带 UUID 就把它视为不可伪造的端到端证明。挑战码不能出现在公开聊天、URL 日志或分析事件中。

### 2.3 房间访问

- 房间密码只在 Otherlife 后端校验，存储使用密码哈希或适当的秘密验证机制；禁止将密码同步给 LSL 脚本。
- 后端签发短时、限定房间、限定 UUID/用户、限定用途的授权票据；LSL 只接收执行门禁所需的最少信息。
- 票据必须可撤销、过期，且不能作为 SL 账号认证凭证。
- “通知 LSL 脚本发放通行权”必须以目标 Parcel 的实际权限 API、脚本所有权和 SL 平台限制验证为前提；服务端不能假设可远程任意修改任何土地的 Pass List。

## 3. SL 土地、锚点与权限模型

### 3.1 土地布局是运营方案，不是已验证平台能力

目标可评估三种供给：

- **临时隐私空间**：小型 Parcel/空间池，按预约分配，结束后撤销临时权限并清理对象。
- **专属房间**：固定 Parcel 或经验证的空间方案；房间额度由 Otherlife 权限服务和 SL Parcel 实际可用 Land Impact 共同约束。
- **BYOL（自带土地）**：用户在自己有权限管理的土地上部署接入组件；平台不得因安装控制器而获得土地所有权或超出用户授权的管理权。

4m × 4m 微格、16m × 16m 房间、每房 100 LI、同一 Region/同一所有者共享 LI 池等数值全部是**待核实运营假设**。必须按目标 Mainland/Private Estate、土地所有权、群组、Parcel 面积、Region 上限及当时 SL 规则分别验证。不能把 Parcel 面积、Region 总容量和房间预算混为一谈。

### 3.2 权限原则

- 土地产权、地块切分、公开搜索、地形编辑和跨地块隐私设置由土地所有者/授权管理者掌控；Otherlife 平台不越权修改。
- 房间门禁、Otherlife 成员资格、共同管理者、伴侣权限和踢出操作由 Otherlife 权限服务管理，并通过最小权限的 LSL 控制器执行。
- 里世界 UI 只呈现当前用户确实有权执行的动作；每次修改均记录操作者、目标、时间、旧值/新值和结果。
- “Set to Group”与“Deed to Group”不能混为一谈。部署必须说明对象/Parcel/群组的实际 owner、group、权限和 LI 归属，禁止自动 Deed 土地或改变产权。

### 3.3 LSL 控制器限制与看门狗

不得在没有脚本原型前承诺以下能力：任意查询 Parcel 全部对象 UUID、识别“最新超额对象”、跨权限退回对象、无条件重置 Pass List、实时修改任何 Parcel 的权限。

尤其要注意：仅有 llGetParcelPrimCount() 一类计数结果，并不能自然推导出超额对象的 UUID 或创建顺序。任何自动退回策略必须先证明脚本能合法取得对象清单、拥有相应权限，并能区分房主/访客/管理员对象。

MVP 安全策略：
1. 先做只读计数、告警和人工清理；
2. 明确允许对象 owner/group、对象来源和房间额度；
3. 经过真实土地测试后，再开放自动清理；
4. 自动动作必须有 dry-run、审计日志、误退回恢复路径和房主紧急停用开关。

Sit 锁定不是安全沙箱。它不能保证飞行、移动 HUD、传送、第三方脚本或其他客户端行为被禁用；必须把坐姿限制视为 UX/空间引导，而不是安全边界。

## 4. 锚点路由与跨世界会话

每个 Otherlife 房间可以声明：

- **shared**：房间绑定一个或一组经验证的 SL 锚点会话。只有在同一锚点且 SL 会话状态足够时，才可尝试只切换 Otherlife 房间；跨锚点需要明确的用户确认和 SL 原生传送流程。
- **independent**：房间不要求所有用户绑定同一 SL 锚点；无 SL 用户使用 Otherlife 原生 Avatar。SL 用户可选择保持锚点会话并以授权方式呈现，或退出 SL 会话后进入纯独立模式。

规则：
- “1–3 秒秒切”、任意锚点后台静默 TP、数百人同场均为性能/平台假设，不是保证。
- SL TP 必须通过 Viewer 正常且用户可见的传送流程；不得绕过服务端权威或在用户不知情时传送。
- 不同锚点之间无法证明能获得完整 SL Avatar 更新时，使用 Otherlife 原生替身或明确的占位状态。
- 房间服务只同步 Otherlife presence、坐标、动作语义和必要交互状态；不转发 SL 登录凭据或未经授权的 SL 资产。

## 5. Avatar、资产和互动兼容

### 5.1 角色呈现与替身

- Hybrid 用户在其合法 SL Viewer 会话内可呈现 SL Avatar；Otherlife 独立端显示用户自有或明确获授权的 Otherlife Avatar。
- 跨端替身必须是独立资产，不得由未获授权的 SL Mesh/贴图/动画重建。
- 同一用户的身份关联不意味着其 SL 外观资产可以自动复制到 Otherlife CDN、Web、手机或其他用户设备。
- 远端表现可使用用户选择的 Otherlife 替身、通用占位形象或仅显示名字/状态。

### 5.2 动画

- Hybrid Mode 优先保留 Viewer 在 SL 会话内合法获得的原生动画表现；不得假设本地播放某个动画 UUID 就会自动同步给其他客户端。
- Otherlife Runtime 使用自有/授权的动画格式（例如 BVH、glTF Animation、VRM 表情）和显式骨架映射。
- Bento/SL 骨架到 Otherlife 骨架的映射是有损适配，需要骨骼覆盖率、关节轴、比例、表情通道、许可来源和动作质量测试。
- Jolt 等物理状态驱动动画只负责产生语义状态或授权的姿态结果，不得让 SL 权威位置与 Otherlife 物理互相覆盖。

### 5.3 SL 家具、AVsitter 与 HUD

- SL 原生家具/AVsitter 的菜单、姿态和脚本只在 SL 原生会话及其许可边界内工作。
- Viewer 本地可研究 Linkset 的表现层映射，但必须确认附件/对象归属、坐姿状态、动态 Rez 子对象、菜单交互和坐标变换；不应把任意 SL Linkset 复制到 Otherlife 服务器或独立客户端。
- 互动家具跨世界方案优先采用 Otherlife 自有 Pose Slot、家具状态机和授权动画；SL 蓝框菜单不能假设可直接转成通用 JSON 菜单。
- HUD 的可见、点击、脚本事件、服务器端动作是不同能力，必须建立兼容矩阵；“HUD 显示正常”不代表完整兼容。

## 6. Web 与移动端路线

### 6.1 Web Standalone（中期）

候选技术：WebGPU + Three.js/Babylon.js + WASM 物理模块。只连接 Otherlife 身份、房间、同步和 CDN；只加载 Otherlife 自有或授权的 glTF/VRM 资产。WebGPU 可用性、设备能力、浏览器策略、PWA 安装体验和移动端内存必须做能力检测与降级。

### 6.2 PC 辅助节点 + 手机 WebGPU（远期实验）

该方案拆分为三个逻辑组件：

1. **PC Companion Node**：可保持用户主动登录的 SL 会话，并向已授权本地手机会话提供允许的控制/状态桥接。首阶段不承诺真正无头运行。
2. **Signaling/Relay**：只负责配对、会话协商和必要的加密转发；优先 LAN/直连，失败后才评估中继。必须做端到端认证、重放保护、速率限制和流量成本监控。
3. **Mobile WebGPU Client**：加载 Otherlife 自有/授权场景和 Avatar；本地渲染、本地相机与输入；接收明确允许的状态消息。

**关键约束：PC 端不得把 SL 衍生的 Mesh、贴图、动画文件、可重建资产数据或私有缓存转发给未登录 SL 或无相应授权的手机端。** 即使手机与 PC 属于同一用户，内存加密、短时会话或禁止落盘也不能自动使资产转发获得许可。

### 6.3 无头算力节点的可行性门槛

关闭 SwapChain 不等于 Viewer 可以无 GPU、无渲染上下文地运行。Viewer 的网络、Avatar、动画、资产、UI 和物理更新可能与渲染线程/GL 资源生命周期耦合。

因此必须分阶段实验：
- P0：桌面 Viewer 正常渲染，建立 Companion IPC/本地安全通道；
- P1：隐藏/最小化窗口，测量 GPU/CPU/内存与会话稳定性；
- P2：尝试关闭呈现但保留必要图形上下文，确认是否可维护；
- P3：只有在架构上可行且平台政策允许时，才考虑真正 headless 或独立协议代理。不得以伪造 SL 客户端/协议绕过官方会话。

若 Viewer 必须保留图形上下文，则采用低功耗隐藏窗口或将允许的计算任务抽离为独立进程，而不是宣称 0 GPU。

### 6.4 实时协议与容量

姿态通道可采用二进制、序列号、时间戳、增量压缩和四元数；资产目录通道只允许 Otherlife 自有/授权资产。20–30Hz、150–300 bytes/frame、15 人 20–60KB/s 均为待测目标，应纳入协议基准测试，不得当作确定带宽。

WebSocket/WSS、WebRTC DataChannel 和局域网连接应根据 NAT、浏览器能力、可靠性/有序性需求选择。必须定义重连、丢包、乱序、背压、版本协商和降级策略。

## 7. 资产安全与隐私

- 不开发 SL 资产导出、抓取、批量下载、转存或重建接口。
- 不将 SL 私有缓存、SL 资产 UUID 清单或未经授权的衍生资产发送到 Otherlife 服务、CDN、手机或其他客户端。
- Otherlife 资产必须记录创作者、来源、许可范围、可否修改/转赠/交易、撤销和版权投诉状态。
- “不落盘”不能保证资产不可复制：浏览器内存、GPU Buffer、截图、调试器、系统转储和已渲染像素都可能泄露内容。清零属于纵深防御，不是版权或保密保证。
- ECDH + AES-GCM 只解决传输/会话加密的一部分；还需身份认证、密钥派生、nonce 唯一性、重放防护、前向保密策略和密钥销毁。
- 对用户数据实行最小化收集、用途限制、保留期限、删除/导出流程和访问审计。

## 8. 开源许可与平台合规

- 不以“动态 DLL/SO 隔离”作为自动满足 LGPL/GPL 的结论。必须逐文件检查许可证、修改文件、链接方式、用户替换/重新链接权利、对应源码提供、NOTICE 和分发义务。
- SL Viewer 的具体许可证与 Linden Lab Third Party Viewer Policy、商标、服务条款和资产规则分别审查；开源许可合规不等于平台政策合规。
- 任何商业化、账号绑定、收费土地服务、外部身份关联和跨端资产处理，在上线前由熟悉相关条款的人员复核。
- DMCA/版权投诉流程应有明确入口、证据保存、通知/反通知处理、重复侵权者政策和法定时限评估；“24 小时下架”可作为内部 SLA 目标，但不得冒充法律规定。
- 不得以“技术中立”“摄影工具”“只收法币”等措辞替代真实行为合规审查。

## 9. 断联与独立运营预案

目标是在 SL 接入受限时，Otherlife 的自有账号、好友关系、房间配置、活动、原创/授权资产和消费记录仍可继续运营。

必须做到：
- Otherlife 身份、社交、房间和资产服务不依赖 SL 登录可用性；
- SL UUID 关联可撤销，不能作为唯一用户主键；
- SL Adapter 可通过 feature flag 关闭，且不会影响 Standalone 服务；
- 客户端能安全退出 SL 会话并释放 SL 资源，然后进入独立模式；是否能不重启必须通过真实 Viewer 生命周期实验确定；
- 定期演练 SL 服务不可用、策略变化、第三方 Viewer 政策变更、身份绑定撤销和资产下架。

“无缝切换”“次日断联”是业务目标，不能在未验证进程生命周期和数据独立性前承诺。

## 10. 里程碑与验收

| 阶段 | 目标 | 必须交付的证据 |
|---|---|---|
| A0 架构与政策审计 | 事实/假设/风险分离 | 源码路径、官方政策链接、权限矩阵、风险清单 |
| A1 双模边界原型 | 验证模块可独立初始化 | Hybrid 正常登录；Standalone 不触发 SL 网络；冷启动/退出日志 |
| A2 身份与锚点 PoC | 绑定 challenge、房间授权、LSL 原型 | 重放/过期/暴力尝试测试；实际 Parcel 权限测试 |
| A3 SL Avatar 表现 | 只在授权 SL Viewer 会话内呈现 | 双账号、附件/HUD/动画/回退测试 |
| A4 Otherlife 独立世界 | 自有 glTF 场景、Avatar、房间同步 | 无 SL 账号的双客户端测试 |
| A5 Web/PWA | 独立端跨浏览器体验 | 浏览器兼容矩阵、设备内存/帧率、网络测试 |
| A6 PC Companion | 本地配对与允许的状态桥接 | GPU/CPU/内存、断线/重连、安全测试 |
| A7 Mobile WebGPU | 自有资产的手机渲染 | 真机性能、热耗、内存、低端机降级 |
| A8 规模与运营 | 容量、版权、隐私、SRE | 压测、审计、灾备、投诉与断联演练 |

当前仓库 M0–M4 的 PC Viewer 任务仍按其专门任务书推进。Web、手机、PC Companion、SL 土地自动化属于后续阶段，不得挤占或伪装成当前 M0–M4 已完成内容。

## 11. 决策状态标签

每个设计项在开发任务、PR 和测试报告中使用以下标签：

- **VERIFIED**：有源码证据和/或可复现测试，注明 commit、环境和步骤。
- **PROPOSED**：设计目标，尚未验证。
- **BLOCKED**：受平台政策、API、硬件或环境限制阻塞，记录证据。
- **REJECTED**：已证伪或风险不可接受，保留原因。
- **DEFERRED**：有意推迟，不进入当前里程碑。

任何性能、容量、兼容率、零残留或无损切换承诺，必须附基准环境、测量方法和原始结果。


---

## 12. 土地分区与 LI 运营模型（PROPOSED）

本节把产品设想转成可验证工程约束。以下面积、LI 和容量仅为初始模型，不构成 Linden Lab 对特定土地的容量承诺。

### 12.1 Zone A / Zone B

- **Zone A：公共锚点大厅**，负责说明、体验引导和用户自愿进入 Otherlife 的入口。
- **Zone B：隐私空间池**，用于预约房间、专属房和 BYOL 接入。
- 跨 Parcel 可见、聊天、语音、对象交互等隐私设置必须逐项检查。不能把一个 UI 开关描述为能够自动关闭所有跨地块通信。

### 12.2 三类土地供给

| 类型 | 初始规划参数 | 必须验证的事项 |
|---|---|---|
| 临时隐私空间池 | 4m × 4m 微格；每格拟部署 1 LI 控制器 | 最小 Parcel 面积、切分权限、控制器 LI、Pass List API、脚本 URL 生命周期、并发和回收 |
| 专属房间 | 16m × 16m 房间；目标 100 LI 互动家具额度；建筑/环境优先使用 Otherlife 自有 glTF | Parcel 实际 LI 分配、owner/group/deed、对象计数口径、房间间隔离和房主权限 |
| BYOL | 用户自有/获授权土地部署最小接入组件 | 土地所有者授权、脚本权限、撤销/卸载、对用户既有土地设置的最小影响 |

4096–8192m² Region、1406–2812 LI、100 LI/房间、同一 owner/group 下 LI 是否共享等数字，必须以目标土地类型、Region 配置和当时 SL 规则实测；不得由面积简单线性推算。

### 12.3 Pass List 与自动清理安全规则

- llRequestURL、llAddToLandPassList、llEjectFromLand、llResetLandPassList、llGetParcelPrimCount、llReturnObjectsByID 等函数只作为调查清单；逐项核实当前 LSL 文档、权限、事件上下文、参数和运行限制。
- 禁止以 llResetLandPassList 作为常规回收动作，除非证明不会清除房主已有或其他业务需要的授权。优先只撤销本系统创建且可追踪的授权。
- llGetParcelPrimCount() 返回计数不等于得到对象 UUID、创建时间或“最新超额对象”。在没有可靠对象清单与权限证明前，不得自动退回对象。
- 100 LI Watchdog 的 MVP 顺序为：只读监控 → 告警 → 房主确认清理 → 经实测后才考虑有限自动化。必须有 dry-run、审计、紧急停用和误操作恢复方案。
- 每个控制器只管理明确登记的 Parcel/房间；不能接受任意用户传入目标 UUID 后执行越权操作。

### 12.4 Set to Group 与 Deed to Group

产品 UI 必须把对象设组、Parcel 设组和土地 Deed 给 Group 分开呈现。任何自动化均不得执行土地 Deed 或改变产权。部署文档须列明土地 owner、group、对象 owner/group、LI 计数和回收责任。

## 13. Anchor Policy 与跨世界路由（PROPOSED）

每个 Otherlife 房间可配置：

- shared：房间关联一个明确的 SL 锚点会话。只有在参与者处于同一锚点、SL 会话有效且真实测试证明 Avatar 可见性满足要求时，才允许只切换 Otherlife 房间状态。跨锚点必须走用户可见、遵守 SL 原生规则的传送流程。
- independent：房间不要求统一 SL 锚点。无 SL 用户使用 Otherlife 原生 Avatar；Hybrid 用户可以保持 SL 会话并在本地 Viewer 内呈现，或退出 SL 会话后进入 Standalone。

同锚点房间切换、1–3 秒切换时间、静默 TP 和人数上限均为待测目标，不是服务保证。不同锚点无法证明 SL Avatar 网络可见性时，远端应显示 Otherlife 原生替身或占位状态。

## 14. Avatar、家具与脚本的边界细化

### 14.1 SL Avatar 与 Otherlife 替身

- SL Avatar、Mesh、贴图、附件和 AO 在 Hybrid 模式中仅按 SL Viewer 会话及平台规则使用。
- Standalone/Web/PWA/手机端默认只接收 Otherlife 自有或明确授权的 Avatar、网格、贴图和动画。
- 不得把 SL 资产转换为 KTX2、简化 Mesh、烘焙 BoM 或生成 Asset Hash List 后转发给未登录 SL 的客户端。压缩、降采样、加密、短时内存和禁止落盘都不会自动产生资产授权。
- 用户可主动选择并维护独立 Otherlife 替身；身份绑定不代表外观自动同步。

### 14.2 动画与物理

- SL AO/动画 UUID 的本地播放只表示当前 Viewer 会话内的播放能力，不等于独立端可取得动画内容或自动同步。
- Otherlife 动画管线只处理自有或明确授权的 BVH/glTF/VRM 动画，并通过版本化 Rig Retarget Map 适配。
- Jolt（如最终选用）负责 Otherlife Runtime 的物理状态；不得将本地物理结果写回 SL 服务端权威坐标。
- Bento 表情、手指、坐姿偏移和弹簧骨分别建立能力矩阵，不以“骨架映射完成”代替动作质量验收。

### 14.3 SL 家具、AVsitter 与 HUD

- SL 原生家具、AVsitter 菜单、动态 Rez 子对象和蓝框交互首先限定在 SL Viewer 会话内。
- 本地 Viewer 可研究 Linkset 的渲染白名单与表现坐标映射，但白名单只影响本地呈现，不构成资产导出或跨世界复制许可。
- Otherlife 独立家具采用自有 Pose Slot、家具状态机和授权动画。不能假设任意 SL 蓝框菜单可无损转换为通用 JSON 菜单。
- HUD 的显示、输入、脚本事件和服务器动作分别测试；不能用“HUD 仍显示”推导“HUD 完整兼容”。

### 14.4 脚本运行时

- SL LSL 脚本继续由 SL 平台原生执行；Otherlife 不实现 LSL 兼容虚拟机。
- Otherlife MVP 使用受限预设组件与 JSON Schema。只有完成威胁模型、资源配额、权限模型和沙箱逃逸测试后，才评估 Luau 等通用脚本运行时。
- AVpos/记事卡导入器只能导入用户有权使用且格式已确认的参数/姿态数据；导入不应隐式提取动画或资产字节。

## 15. PC Companion、Web 与手机端的分阶段路线

### 15.1 允许的数据类型

PC Companion 与手机之间默认只交换：
- 配对会话、短时授权和设备状态；
- Otherlife Presence、位置/朝向、动作语义和经授权的交互事件；
- Otherlife 自有或明确授权资产的 manifest/hash 与下载许可。

默认禁止交换 SL 私有缓存、SL 资产字节、可重建的 SL 衍生 Mesh/贴图/动画、未授权资产 UUID 清单。

### 15.2 计算管线边界

原设想中的 JPEG2000 解码、BoM 烘焙、SL Mesh 减面、KTX2 转码和手机端 SL Avatar 实时渲染，不能作为默认实施管线。只有资产权利、SL 平台政策和端到端数据流均获得明确审查结论后，才能单独提交变更提案；在此之前，相关计算只可用于 Otherlife 自有/授权资产。

对于允许的 Otherlife 资产，可评估：
- KTX2/Basis Universal 编码；
- Meshopt/Draco 压缩和顶点量化；
- LOD、材质合批与 Draw Call 优化；
- 由 PC Companion 辅助预处理，但 CDN 发布仍由 Otherlife 资产服务控制。

### 15.3 Headless 验证阶梯

关闭 SwapChain 不代表 0 GPU，也不证明 SL Viewer 可作为无头服务运行。验证顺序：
1. 正常桌面 Viewer + 本地 IPC；
2. 最小化/隐藏窗口并测量 CPU、GPU、内存和会话稳定性；
3. 保留图形上下文但停止呈现，确认网络/Avatar/动画生命周期；
4. 评估真正 headless 或独立 Companion 进程的必要条件。

如果 SL Viewer 依赖图形上下文，则接受低功耗隐藏窗口或把不涉及 SL 资产的计算抽离为独立进程；不得为实现“无 GPU”而伪造 SL 协议客户端。

### 15.4 Web/PWA

Web Standalone 只连接 Otherlife 身份、房间、Presence、同步和资产 CDN。WebGPU 需做 feature detection，并提供 WebGL/低画质/不支持设备降级。PWA 缓存策略仅针对 Otherlife 自有/授权资产；不得以禁用 IndexedDB/CacheStorage 作为 SL 资产转发的合规依据。

## 16. 身份、隐私与运营安全补充

- 绑定 challenge 必须有一次性消费、过期、限流、失败锁定、审计、撤销和用户确认；6 位码不是高熵凭证，不能单独作为强认证。
- ECDH + AES-GCM 需要认证密钥交换、KDF、唯一 nonce、重放防护、密钥轮换/销毁和设备撤销；加密不能替代授权。
- 内存清零属于纵深防御，不等于零残留或防复制保证；GPU Buffer、截图、调试器和系统转储仍可能暴露已渲染内容。
- DMCA/版权投诉入口、证据留存、通知/反通知、重复侵权者政策与下架 SLA 必须按实际司法辖区和平台规则审查。24 小时可作为内部目标，不应表述为普遍法定时限。
- 12–24 个月独立化是业务目标，不是固定交付承诺。通过 feature flag、独立身份/社交/房间/资产服务和定期断联演练降低 SL 依赖。

## 17. 对原始方案的关键冲突裁决

| 原始设想 | 当前架构裁决 |
|---|---|
| Dummy Region 作为 Standalone 启动捷径 | 不作为默认方案；先隔离 Runtime 并证明依赖 |
| SL 资产瘦身后通过 PC 推送手机 | 默认禁止；手机使用 Otherlife 自有/授权替身与资产 |
| 关闭 SwapChain 即 0 GPU Headless | 不成立；必须按 Headless 阶梯测量 |
| LI 监控器发现最新超额对象并自动退回 | 未证明可获得对象 UUID/创建顺序前禁止自动退回 |
| llResetLandPassList 作为每次房间回收 | 默认禁止；仅撤销本系统可追踪授权 |
| 100 LI/房间与 Region 总 LI 推算 | 待目标土地实测，不视为固定配额 |
| AVsitter 蓝框菜单 100% 跨世界透传 | 仅在本地 Viewer 会话内研究；独立家具走 Otherlife 自有 Pose Slot |
| 不落盘 + AES-GCM = 资产无法复制 | 不成立；只作为传输与内存保护的一部分 |
| 不重启无缝脱壳 | 待 Viewer 生命周期实验，允许先采用安全重启/重新初始化 |
| 12–24 个月完全独立 | 战略目标，按可验证里程碑推进 |




---

## 18. SL Marketplace → Otherlife 双端资产权益交付（PROPOSED / SECURITY REVIEW REQUIRED）

> 本节仅记录商业流程构想，不是当前 M0–M4 开发任务。目标是让用户购买官方或入驻创作者的 SL 商品后，获得对应的 Otherlife 原生 glTF 资产权益。两端可以是同款设计，但 SL 与 Otherlife 的模型、材质、骨架、动画和交互实现应分别按各自许可与运行时制作。

### 18.1 双通道核销模型

| 通道 | 触发时机 | 适用范围 | 限制 |
|---|---|---|---|
| A：Marketplace ANS/SLM | SL Marketplace 网页订单产生后，Marketplace 向商家配置的外部 ANS Processor 发送交易记录 | 网页商城购买；记录包含商品和订单行信息 | 不覆盖 SL 游戏内实体店购买；ANS 是非官方支持接口，稳定性与未来可用性不能视为保证 |
| B：SL 商品内 LSL 核销器 | 用户在 SL 中触摸/使用随商品交付的核销器或 HUD | 可作为游戏内商店购买后的领取入口，也可作为 ANS 未完成时的补充入口 | LSL HTTP 请求的身份与来源校验必须单独设计；不能把客户端脚本内自报字段当作权威购买证明 |

两条通道最终只能调用同一个后端权益服务（Entitlement Service）。不得由 ANS 接收器或 LSL 脚本直接决定资产所有权。

### 18.2 SKU 与权益账本

后端维护版本化映射表，例如：

| SL 商品标识 | Otherlife 资产标识 | 权益规则 |
|---|---|---|
| Marketplace ItemID / 商家内部 SKU | Otherlife Asset ID | 永久拥有、限期许可、版本升级或其他明确规则 |

建议至少保存：
- 商家/创作者 ID、SL Merchant UUID、Marketplace ItemID、Otherlife Asset ID 和映射版本；
- ANS 的 TransactionID、Location（订单行标识）、PayerKey、ReceiverKey、Type、金额/币种及原始通知摘要；
- 游戏内核销事件的 SL UUID、商品 SKU、核销器/对象标识、请求时间、验证结果；
- 权益授予、撤销、退款/争议处理和管理员操作的审计记录。

权益唯一键应以可信交易标识为核心，例如 Marketplace 的 MerchantKey + TransactionID + Location；不能只用“SL UUID + SKU”作为唯一交易键，否则同一用户合法重复购买可能被错误吞并。另设用户/商品层的重复授予规则：同一权益是否可重复购买、堆叠或升级，由商品策略明确决定。

ANS 的交易记录区分 PayerKey（付款购买者）与 ReceiverKey（接收者）。必须明确礼物订单的权益归属策略：默认可选择授予 ReceiverKey，并把 PayerKey 保留为付款审计信息；不能不加区分地把 PayerKey 当成最终收件人。

### 18.3 ANS/SLM 验证与适用边界

Second Life Wiki 的 ANS 文档说明，ANS/SLM 可向外部网站发送 Marketplace 交易记录，且覆盖 Magic Box 与 Direct Delivery；记录包含 PayerKey、ReceiverKey、TransactionID、ItemID、Location 等字段。该文档同时明确指出，ANS API/文档并非 Linden Lab 提供或支持，Linden Lab 不保证其按文档工作。

ANS/SLM 的验证方式不是脚本自带 HMAC：文档描述的是请求头 X-ANS-Verify-Hash，与商家配置的 Salt Code 及查询字符串计算出的 SHA-1 值进行比对；VerifyKey 在 ANS/SLM 中为空，Region 字段为 SLM。实现时必须严格按当前实际收到的请求格式和商家配置页面验证，不能照搬旧 ANS/XS 的 VerifyKey 流程。

接收端要求：
1. HTTPS 接收端只接受预期的 ANS/SLM 请求格式；
2. 按当前 ANS/SLM 规范验证 X-ANS-Verify-Hash、商家 Salt Code 和完整查询字符串；
3. 检查 MerchantKey、Region、ItemID、交易类型和必需字段；
4. 将原始通知安全留档，先完成验签/校验，再进入异步处理；
5. 以交易/订单行标识幂等处理重复通知，并处理 Redelivery 与重复投递；
6. 对不合法、字段缺失、签名不匹配或映射不存在的请求拒绝发放并告警。

ANS 文档属于社区维护的非官方接口说明，部署前必须在真实商家账户上做端到端验证，并监控通知延迟、失败率和字段变化。不能将“秒级到账”作为 SLA 保证。

### 18.4 LSL 核销器与身份字段

Second Life 的 llHTTPRequest 文档列出了模拟器添加的请求头，包括 X-SecondLife-Shard、X-SecondLife-Owner-Key、X-SecondLife-Object-Key 等。它们可用于识别请求所携带的 SL 环境和对象/所有者上下文，但不能简单表述为“外部无法伪造的密码学签名”。

特别注意：
- X-SecondLife-Owner-Key 表示发起 HTTP 请求的对象所有者上下文，不必然等于当前触摸者；对象 Deed 给 Group 时还可能体现群组所有权。
- 脚本应在 touch_start 等事件中读取 llDetectedKey(0)，并在需要时要求触摸者等于 llGetOwner()；后端分别记录对象 owner 与触摸者，不可混为一人。
- HTTP 请求头是可被普通 HTTP 客户端自行构造的字段。除非额外建立了可验证的信任机制，否则后端不能仅凭 X-SecondLife-Shard 或 X-SecondLife-Owner-Key 就认定请求绝对来自真实 SL 模拟器。
- 将静态 HMAC 密钥嵌入发给所有买家的 LSL 脚本，不能形成可靠的服务端秘密；脚本分发后，不能把该密钥视为只有服务器知道的凭据。时间戳也不能代替一次性 nonce、重放检测和交易核验。

因此，LSL 通道当前应标记为 **需要安全 PoC**。在验证出可抵抗外部伪造和重放的方案前，LSL 请求最多用于启动领取流程或提供候选身份线索，不得单独作为高价值资产发放的最终购买凭证。应评估一次性挑战、短时令牌、对象实例绑定、速率限制、风控和人工争议处理；任何方案都必须说明攻击者能否复制脚本/对象、读取配置、重放请求或从外部直接调用 API。

### 18.5 绑定、待领取权益与用户引导

- 已绑定 Otherlife 的 SL UUID：后端在交易核验成功后，按权益规则写入该 Otherlife 账户的资产库，并通过客户端推送/轮询提示新资产入库。
- 尚未绑定 Otherlife 的 SL UUID：先写入 Pending Entitlements，不发放可下载资产 URL；用户完成 Otherlife 注册后，通过独立的 SL 身份绑定流程证明对该 UUID 的控制权，再把待领取权益迁移到其账户。
- 引导链接应使用短时、一次性、不含密码或长期 bearer token 的深链；页面显示待领取商品摘要，绑定成功后由服务端原子消费待领取记录。
- 绑定流程必须支持撤销、账号恢复、重复绑定冲突处理和审计；不得把“知道一个 SL UUID”当作控制该账号的证明。

### 18.6 权限、退款与创作者规则

- Copy / No-Transfer 可降低商品被转送给其他 SL 账号后重复领取的风险，但不能单独证明购买事实，也不能阻止同一所有者复制/多次使用核销器；后端必须幂等并按交易/权益规则判定。
- No-Transfer 是产品权限策略，不应被写成 Linden Lab 强制要求。不同商品的 Copy/Modify/Transfer 组合应由创作者和商品类型决定，并在 Marketplace 实际权限设置中核验。
- ANS 网页订单可用交易记录验证；游戏内实体店没有 Marketplace ANS 订单记录，必须另行设计可靠的购买凭证。不能假设一个公开 LSL HTTP 接口天然知道用户是否实际付款。
- 对人工退款、欺诈争议或订单撤销，应保留交易与资产版本的关联。撤销权益前需检查用户是否已合法获得更新/衍生权益、是否涉及转售或消费记录；操作应可审计，并按条款提供申诉路径。
- 第三方创作者接入前必须签署资产权利与再分发授权，明确 glTF 版是否允许修改、下载、复制、转赠、交易、撤销和下架。平台不能仅凭 SL 商品上架事实推定创作者拥有 Otherlife 版本的全部权利。

### 18.7 样板商品与商业验证

首批可考虑少量官方双端旗舰款（例如互动床、基础服装/发型），用一份合法拥有的源资产分别产出 SL 版和 Otherlife 原生版。环境类资产若在 Hybrid 模式中本来就被遮罩或不需要 SL 侧呈现，不必为了“双端同款”重复上传和占用 LI。

互动家具两端可以保持视觉一致，但 SL 版使用其原生脚本/AVsitter 机制，Otherlife 版使用自有 Pose Slot、状态机和授权动画；不能把 SL 脚本或第三方动画资产直接复制到独立端。

第三方创作者工具链的目标是“一份源文件、两套经过授权的导出产物”，但需提供许可声明、导出配置、SKU 映射、测试验证和收益/权益审计。首批样板完成真实购买、核销、绑定、重复通知、礼物订单、退款和攻击测试后，再考虑开放给入驻创作者。

### 18.8 当前状态

本节全部为 **PROPOSED / UNVERIFIED**。ANS 的字段与验证方式有社区文档依据，但接口非 Linden Lab 官方支持；LSL 请求头可作为上下文信息，不能直接等同于不可伪造的签名。尤其是游戏内购买的权威证明仍是未解决的安全设计问题。

不进入当前 PC M0–M4 范围。未来若启动，应单独建立 Marketplace ANS 接收器 PoC、LSL 核销器 PoC、威胁模型、端到端交易测试和创作者授权规范。

