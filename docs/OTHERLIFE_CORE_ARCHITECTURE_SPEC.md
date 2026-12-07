# Otherlife 核心系统架构规范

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

## 16. 独立世界模型与世界网络（PROPOSED / CORE PRODUCT DECISION）

### 16.1 不设统一的 Otherlife 全球地图

Otherlife 不采用一张由所有用户空间拼接而成的统一地理地图。**每一个空间都是一个独立世界（Independent World）**，拥有自己的世界边界、地形、景观、环境、建筑、物品实例、访问规则和运行状态。世界之间不存在必须连续的地理邻接关系。

- Otherlife 平台级不维护一张要求所有世界共用坐标系的全球地形图。
- 森林世界、海洋世界、沙漠世界、私人住宅世界和商业城市可以采用完全不同的尺度、地貌、环境参数与美术风格。
- 每个世界可以有自己的局部地图、导航图或编辑器视图；这些地图只描述该世界，不构成平台级总地图。
- 世界之间的关系是身份、访问权限和链接关系，不是地理上的相邻关系。

### 16.2 世界独立性与共享基础设施

每个世界在逻辑上独立，但底层基础设施可以多租户共享。建议以稳定的 world_id 作为世界主标识，并将持久化定义与短暂运行实例分离：

- **WorldDefinition**：持久化世界元数据、世界配置、模板/Seed、地形与分区数据、季节/环境配置、权限、访问地址和内容引用。
- **WorldContent**：该世界用户拥有或获授权的建筑、家具、装饰、商品实例及其状态。
- **WorldRuntimeInstance**：世界当前运行时实例，负责加载场景、Avatar、物理、交互和实时同步；可独立创建、休眠、恢复和卸载。
- **WorldMembership**：用户、角色或服务在某世界中的成员资格、角色权限和访问期限。
- **WorldGateway**：负责世界目录解析、访问授权、传送/切换、会话建立与客户端路由。

**世界定义和用户建造成果持久保存；运行实例可以按需出现和消失。** 无人访问时可保存必要状态并释放运行资源；有人进入时再加载或恢复。卸载运行实例不得删除世界身份、地址、资产引用、用户内容或权限记录。

### 16.3 世界之间通过 Gateway 连接

跨世界访问不依赖地图上的道路、海岸或相邻坐标，而通过显式入口完成，例如世界链接、邀请、收藏、好友访问或传送门。

Gateway 必须在切换前后执行：验证目标 world_id 与世界状态；检查公开/私人/邀请制访问策略；建立目标世界会话并加载目标世界独立的环境与坐标系；按目标世界策略创建或恢复用户 Avatar 表现；完成切换后清理源世界的临时运行状态，并保留必要的离开/重连语义。

跨世界传送是会话和场景切换，不意味着两个世界共享物理空间、地形坐标或连续模拟。

### 16.4 Resident 与 Commercial 均拥有独立世界

- **Resident**：每位用户/租户获得自己的私人世界。可以从平台提供的经典景观模板开始（如 Ocean、Grassland、Forest、Desert、Farmland），选择适合的季节与环境，并在允许的活动/建造区域布置住宅、家具、花园和获授权商品。模板是可复用的基础资产/生成规则，不是所有 Resident 共用的一张地理地图；每个用户的世界配置、内容实例、权限和状态彼此隔离。
- **Commercial**：租户拥有独立商业世界，可按产品权限自由设计或导入地形、道路、建筑、商店、俱乐部、度假村和活动区域。
- **升级**：Resident 升级为 Commercial 时，保留原 world_id、地址、世界数据、资产实例、成员关系和访问链接；升级改变的是权限、工具和资源配额，不要求搬迁或重建世界。

### 16.5 局部地图、活动区与景观区

地图是单个世界的内部数据和工具，不是 Otherlife 的平台骨架。世界可按自身设计选择完整互动区、可探索区和纯景观区。这些区域的比例由世界设计者决定，不设全平台固定面积比例。远景可以使用低精度地形、程序化植被、实例化和 LOD；需要真实移动、碰撞、物理和交互的区域才启用相应实时计算。Resident 可限制可编辑区域，Commercial 可开放更广泛的开发权限。

### 16.6 多租户运行与隔离要求

独立世界不等于每个世界独占一台物理服务器。运行调度器可将多个世界实例部署在共享计算集群，但必须保持逻辑隔离：场景、对象实例、权限、聊天/互动频道和持久化状态按 world_id 隔离；客户端提交的世界 ID、对象 ID 和成员身份必须由服务端校验；一个世界的休眠、崩溃、资源限额或恶意流量不得破坏其他世界。资源配额按活跃人数、物理/交互负载、存储、网络和资产使用量定义，不能简单用 SL prim/LI 数量换算。

### 16.7 决策状态与验收

本节定义产品与目标架构，不表示上述服务已经实现。当前状态为 **PROPOSED / CORE PRODUCT DECISION**。后续必须验证：世界定义与运行实例可独立创建、休眠、恢复和卸载；共享集群中的世界数据与权限严格隔离；用户可通过 Gateway 跨世界访问；切换不依赖全球地图坐标或 SL Region 邻接；Resident 升级 Commercial 后 world_id 与原有内容、成员和访问地址保持不变。
