> **后端迁移说明（2026-12-07）：** 本文涉及的账号、世界服务、权限、社交、资产、经济、服务端同步等后端需求，现以 [InRealm 后端仓库](https://github.com/danggiatri6-spec/inrealm) 的 `docs/PRODUCT_BACKEND_REQUIREMENTS.md` 和 `docs/ARCHITECTURE.md` 为唯一维护版本。本文保留 Viewer/产品规划历史上下文；不得在此新增后端实现或重复维护后端契约。

# SL Hybrid World Viewer & Otherlife — 核心规划总纲

> **权威开发基线｜PC 优先｜2026-12-07**
>
> 本文整合产品战略、SL 接入边界、Viewer 技术架构、锚点会话、互动体系、Otherlife 服务和商业化原则。它是规划与约束文件，不代表任何尚未通过构建和运行验收的功能已经实现。

## 1. 战略定位与方向冻结

### 1.1 唯一技术方向

项目正式定位为 **SL Hybrid World Viewer**：保留 Second Life 的人物、Avatar 和社交会话能力，以独立世界运行时接管用户看到和参与的世界体验。

此前探索的地块微缩、高空多层原生海洋/土地切换、90 度重力旋转长廊等方案全部冻结。相关代码和文档仅保留在 Git 历史中，不进入新开发路线。

明确禁止：
- 缩小 Avatar、身体、服装、头发、附件、物体、建筑、地形或 Parcel；
- 微缩坐标映射、缩放重布局或借缩放规避 SL 服务端物理限制。

### 1.2 三个系统的职责

| 系统 | 定位 | 核心职责 |
|---|---|---|
| Second Life | 现有虚拟生活与成熟生态 | 当前阶段的登录会话、身份、社交、Avatar 外观与受支持的原生能力 |
| Otherlife | 面向用户的过渡产品 | 新世界体验、活动、独立账号/社交/内容/创作者服务，逐步脱离 SL 依赖 |
| UVW | 面向 2030 年的长期技术平台 | 通用 Avatar、World Runtime、Renderer、Physics、Animation、Networking 和创作基础设施 |

**Otherlife 是产品，UVW 是平台。** Otherlife 可逐步采用成熟的 UVW 模块，但不应等待 UVW 完成才推出；UVW 必须服务多个产品，不得成为 Otherlife 的专属引擎。

## 2. SL Hybrid Viewer 的核心产品模型

### 2.1 SL 原生底座

目标保留并验证：
- 登录、Session、UUID、好友、IM、群组和必要的原生背包/资产加载流程；
- Avatar、Bento 骨骼、Mesh 头/身体/服装、BoM、附件、HUD；
- 受支持的原生姿态、表情、AO 和动画；
- SL 网络循环、AgentUpdate 及 Viewer 原生会话更新。

“保留”必须以实际测试为准。不能承诺所有第三方 HUD、脚本、AO 或附件在混合模式下都能原样工作。

### 2.2 Otherlife 世界层

由独立世界运行时负责：
- glTF 2.0 场景、地形/建筑/水体、现代材质与光照；
- 独立相机、输入、角色控制、重力和碰撞；
- 世界活动、预设交互组件和多人状态同步；
- 后续独立账号、世界持久化、创作者资产与经济服务。

第一阶段先以本地场景验证渲染，不急于实现完整服务端或商业系统。

## 3. PC Viewer 架构与隔离

### 3.1 上游基线和模块隔离

M0–M2 原型以官方 `secondlife/viewer` 为上游基线，暂不直接迁移 Firestorm。选择官方上游的原因是便于跟踪当前渲染管线和构建链；不代表其源码天然“干净”或所有扩展点已存在。

自研模块建议封装在 `indra/newview/hybridworld/`，但目录和 CMake 接入方式必须由目标 commit 的实际构建结构决定。所有修改在独立 fork/分支完成，保留 upstream remote，不直接向官方仓库提交。将来若需 Firestorm UI 生态，先评估移植成本，不预设可以无修改平移。

### 3.2 双坐标模型

严禁用 Otherlife 世界坐标覆盖 SL 服务端权威坐标。

- `sl_transform`：来自 SL 会话/服务端更新的权威状态，只读消费。
- `world_transform`：Otherlife 本地控制器或同步服务驱动的表现状态。
- `presentation_transform`：由适配器计算并应用到 Viewer 的渲染表现，不反写 SL 网络状态。

必须分别追踪 Avatar 根节点、骨骼、Rigged Mesh、Non-Rigged 附件及其子树、名牌、阴影、相机、拾取射线和 HUD。不得假定一个根节点偏移自动覆盖所有对象。HUD 保持既有屏幕空间路径。

### 3.3 渲染过滤：对象级策略，不关闭通用 DrawPool

目标隐藏：
- SL Terrain、Water、Sky/Clouds/环境背景；
- 未挂载 Avatar 的普通 SL 世界物体。

目标保留：
- Avatar 本体；
- 所有合法归属 Avatar 的附件，包括 Rigged/Non-Rigged、Alpha、PBR/glTF；
- HUD、必要粒子/特效、名牌、阴影；
- Otherlife 本地场景。

实现前必须以对象归属和实际 Drawable/RenderType 路径为证据。不能仅凭 `isAttachment`、`getAvatar` 等名称假设覆盖所有情况。不得粗暴关闭 Simple/Alpha/GLTF 等通用 DrawPool。

### 3.4 渲染和空间高危点

1. **天空与光照分离**：隐藏天空几何不等于停用环境光、EEP、IBL 或反射探针更新。必须分别验证背景几何和照明 Uniform/贴图生命周期，避免 Avatar 黑脸或材质失真。
2. **剔除和 LOD**：双坐标后，空间树、视锥剔除、距离/LOD、阴影视锥、遮挡和 impostor 可能仍使用 SL 坐标。逐条追踪并通过运行测试确认。
3. **坐标系**：glTF 通常采用 Y-up 语义，SL Viewer 的世界轴约定需按实际导入/渲染路径核对。只在一个明确边界做转换，避免重复旋转。
4. **色彩空间**：明确 Base Color sRGB 与数据纹理 Linear 的处理，检查曝光、色调映射和环境照明。
5. **深度缓冲**：本地场景必须使用正确的相机、深度附件、深度测试/写入和透明排序；共享 Depth Buffer 是目标，不是未经验证的现成保证。

## 4. 模式生命周期与 Fail-Open 回退

Hybrid World 控制器使用明确状态机，例如：

`Disabled → Entering → Active → Exiting → Disabled`
以及可恢复的 `Failed` 状态。

触发退出/降级的条件至少包括：
- 用户退出快捷键；
- 发起 Teleport、Region 切换或离开锚点会话（按最终产品策略定义）；
- SL 会话断开、Avatar 实例失效；
- Otherlife 同步服务断线或超时；
- 场景加载、渲染或资源管理失败。

退出流程必须停止本地输入接管、恢复 Viewer 原生渲染过滤、恢复相机/焦点/拾取、清理场景对象与 GPU 资源、清理临时角色状态。**“100% 无损”“瞬间原子恢复”不是先验承诺**；只有经过异常退出、重复进入/退出和资源泄漏测试后，才能报告具体可靠性。

## 5. 锚点大厅与 SL 会话可见性

### 5.1 Anchor Session 的作用与边界

锚点大厅用于让参与者保持 SL 会话在线，并尝试让彼此的 Avatar 外观/更新处于 SL 服务端可见范围内。它不是无限距离 Avatar 中继，也不能保证同一 Region 的任意位置都能互相加载 Mesh 穿搭。必须通过真实账号测试确定 Region、距离、人数、更新频率和负载限制。

每位参与者应分配非重叠的驻留点。是否自动传送、是否要求用户确认、是否支持跨 Region，必须遵守 Viewer/SL 正常交互和服务端规则。

### 5.2 休眠舱/静坐体验

“意识接入大厅”可作为 UX 方案：参与者在 SL 侧使用休眠舱或冥想光圈呈现静坐状态，Otherlife 中自由活动。

但必须验证：
- Sit 行为和座位对象是否真正稳定，是否可能被用户操作、脚本、传送或服务器事件解除；
- Sit 不代表所有移动 HUD、武器、飞行、雷达或第三方脚本都被禁用；
- 不应擅自拦截或伪造 SL 脚本/网络行为；
- 进入/退出舱位、断线和传送均有明确恢复逻辑。

### 5.3 普通 SL 用户的体验

普通 Viewer 用户看不到本地 Otherlife 场景，因此大厅应诚实呈现为体验接入空间，而非伪装成真实活动人数。可选用说明牌、演示屏、传送/下载指引和自愿体验入口。Media on a Prim、LSL HTTP 在线牌等均属于 SL 内独立内容，须按 SL 规则实现，不与 Viewer 私有协议混用。

## 6. 动画、HUD 和脚本兼容策略

### 6.1 动画分层

- 站姿、坐姿、舞蹈、Bento 面部/手指：尽量沿用 SL 原生驱动，逐项测试。
- Otherlife 走/跑/跳/坠落：由本地运动状态驱动表现动画；不得假设本地动画会自动同步给 SL 其他 Viewer。
- 原生 AO、第三方动画 HUD 和混合模式移动状态可能互相冲突，需定义优先级、动画覆盖和退出恢复。

### 6.2 HUD 和脚本

HUD 继续在原有屏幕空间渲染路径中工作是目标，但不能因此推断所有 HUD 的服务器交互都能适配 Otherlife 世界坐标。

按功能分类：
- 外观、Alpha、换色、表情 HUD：验证原生会话更新与表现是否兼容；
- AO/舞蹈 HUD：验证静态动作与本地位移动画覆盖；
- 飞行、移动、雷达、武器、传送类 HUD：在 Otherlife 模式中可能与锚点策略冲突，应提示用户或提供明确兼容策略，不能声称“物理隔离即全部失效”；
- SL 场景物体脚本：被隐藏的物体不再作为 Otherlife 交互系统；Otherlife 使用自己的交互组件。

SL 原生脚本仍属于 SL 世界。本项目不是“移除 LSL”，而是 Otherlife 世界不依赖 LSL 执行玩法。

## 7. Otherlife 交互与互动家具

### 7.1 MVP 交互

优先采用预设组件 + JSON 配置：
- Door、Light、Seat、Teleport、Sound、Weather、Trigger；
- 明确参数 Schema、权限、状态机、资源引用和事件白名单；
- 服务端校验会影响共享世界的状态，避免任意客户端执行任意脚本。

后续可评估 Luau 或 QuickJS/TypeScript 沙箱。选择前须比较内存、隔离能力、调试、热更新、跨平台和许可，不预设唯一方案。

### 7.2 床、沙发与 Pose Slot

Otherlife 家具使用自有 Pose Slot、位置/旋转微调、角色身高差和多人同步。用户穿戴的 SL 动作 HUD 是否能驱动 SL Avatar 骨骼并在 Otherlife 表现坐标下对齐，必须实验验证，不能承诺通用兼容。

长期原生家具可采用经授权的 BVH/glTF 动画或自有动画格式，并基于明确的 Rig/Retarget 规范实现实时姿态微调。SL Bento 标准可作为适配参考，不等于任意 SL 动画资产可导出或跨平台使用。

## 8. Otherlife 服务与 PC 多人协议

### 8.1 M0–M3 本地优先

M0–M3 首先验证单机本地 glTF 场景和本地控制，不要求云端服务。M4 才建立最小 Otherlife 同步服务，开发时可使用 localhost。

### 8.2 M4 最小状态协议

可包含：
- protocol_version、world_id、session_id；
- otherlife_user_id、avatar_instance_id；
- 经用户授权的外部 SL UUID 关联（可选，不作为认证凭证）；
- sequence、timestamp；
- Otherlife position、rotation、motion_state、grounded。

不传 SL 资产文件、私有缓存、未授权资产 UUID 或可用于重建资产的内容。服务端必须验证会话资格、序列号、速率、移动边界和身份绑定，并处理重连、乱序、超时和幽灵角色清理。

“单包小于 150 字节”“2 核 4G 支撑数百人”等只能作为待测性能目标，不能写成容量保证。需要根据实际协议、广播扇出、频率、压缩、房间规模和负载测试计算成本。

## 9. 资产、账号与合规边界

1. 不得未经授权提取、复制、持久化、上传、分发或转发 SL 创作者资产。
2. Viewer 自身按 SL 规则运行时的缓存行为与本项目主动导出/转发资产必须区分；不得通过项目代码绕过资产权限或隐私限制。
3. SL UUID 仅可在用户明确授权后作为外部关联标识，不是登录凭证。
4. Otherlife 账号、好友、活动、世界数据和原生资产归 Otherlife 自有服务管理。
5. 不修改 SL 服务端协议，不伪造 AgentUpdate，不绕过登录/权限/内容限制。
6. Viewer fork 的 LGPL 义务、Linden Lab Third Party Viewer Policy、商标、隐私、服务条款和支付规则必须在发布前按当时有效版本逐项审查。法币支付方案不自动意味着合规；任何 L$ 兑换、代理、结算或促销关联均须单独法律/平台政策评估。
7. 不以隐瞒客户端行为、伪装在线人数或误导普通 SL 用户作为获客手段。

## 10. 技术资产标准与移动端边界

当前开发只做 PC 桌面端。Android、iOS、触屏 UI 和移动性能优化冻结，不影响当前 M0–M4。

但 Otherlife 自有场景资产管线从早期就应评估 glTF 2.0、KTX2 和 Draco/Meshopt 等压缩选项。每种压缩格式都要核实目标 Viewer/解码器实际支持情况、许可、CPU/GPU 开销和回退策略，不可仅写入格式名称就视为完成。

未来移动端应作为 Otherlife 原生客户端，使用自有/获授权的低面数 Avatar 资产，与 PC 共用 Otherlife 世界服务；不要求手机登录 SL，也不将完整桌面 Viewer 强行移植到移动端。此路线仅作长期边界，不属于当前执行任务。

## 11. 开发里程碑与验收

| 阶段 | 目标 | 必须通过的验收 |
|---|---|---|
| M0 | 上游源码、构建链和渲染/坐标/附件路径调查 | 固定 commit、可复现报告、证据与 NOT FOUND；完成环境盘点 |
| M0.5 | 官方 Viewer 未修改基线构建 | Windows 本机可构建、启动并正常登录 SL；保存日志与版本 |
| M1 | 单机世界替换 | 场景加载/卸载；环境隐藏而 Avatar/附件/HUD 保留；原生回退 |
| M2 | 双坐标与 Avatar Presentation Adapter | SL 权威状态不变；本地表现移动时全套 Avatar、附件、相机/名牌/阴影/拾取正确 |
| M3 | 本地移动和物理 | 输入路由、走跑跳、重力、斜坡、碰撞、动画映射；SL 聊天/换装/HUD 会话正常 |
| M4 | 双 PC 客户端闭环 | 两个客户端连接同一服务，看到对方实时状态；断线/重连/超时无幽灵角色 |

各阶段按依赖顺序连续执行，但不能跳过验收。源码调查、接口桩、模拟数据或单客户端假同步均不算阶段完成。

## 12. 交付纪律

- 所有代码改动在独立 Viewer fork 分支；规格仓库只存规划、研究、接口和执行记录。
- 开始前检查 Git 状态，不覆盖用户未提交工作。
- 每阶段保留构建命令、工具链版本、测试步骤、日志、截图和 commit。
- 任何无法在当前环境验证的项目必须标记 Blocked/Not Run，不得标记 Pass。
- 最终状态按证据填写，不以路线图或文档存在代替功能完成。

## 13. 相关开发文件

- [项目 README](../README.md)
- [系统架构](ARCHITECTURE.md)
- [Otherlife 与 UVW 战略定位](OTHERLIFE_UVW_STRATEGIC_POSITIONING.md)
- [PC 端 M0–M4 连续执行任务](ANTIGRAVITY_TASK_FULL_PC_M0_M4.md)
- [源码调查报告](SOURCE_INVESTIGATION.md)


## 14. Otherlife 核心系统架构规范

双模客户端、独立账号、SL 无密码身份绑定、土地/LI 权限、跨世界替身、AVsitter/HUD、Web/PWA、PC Companion + Mobile WebGPU，以及 SL 断联预案的统一目标架构见 [Otherlife 核心系统架构规范](OTHERLIFE_CORE_ARCHITECTURE_SPEC.md)。

该规范属于目标架构，不代表功能已实现。当前 PC 开发仍以 M0–M4 任务和本总纲中的验收条件为准；后续可行性调查由 [Antigravity Otherlife 架构任务](ANTIGRAVITY_TASK_OTHERLIFE_ARCHITECTURE.md) 驱动。发生冲突时，先记录源码/平台证据，再修订架构，不得为迎合文档而伪造实现状态。


---

## 15. SL Marketplace → Otherlife 双端资产交付开发工作流（FUTURE WORKSTREAM）

> 独立商业功能工作流；不属于当前 Viewer PC M0–M4，不得阻塞或改变 M0–M4 的验收顺序。启动前须完成 ANS/LSL 安全 PoC、平台政策核查和资产授权审查。

### 15.1 目标与范围

实现“购买 SL 商品后，获得对应 Otherlife 原生 glTF 资产权益”。首期只支持官方自有或已取得明确双端分发授权的旗舰商品。SL 版与 Otherlife 版可保持同款视觉设计，但分别使用各自运行时、模型/材质管线和交互实现。

首期候选：一件基础服装和一件互动家具（例如床）。环境资产不作为双端 SKU 默认范围；若 Hybrid 模式中 SL 环境本来被遮罩，则不为重复展示而消耗 SL 上传费或 LI。

### 15.2 服务端模块边界

后端建议拆分为以下独立模块，避免将交易逻辑塞入 Viewer：

- **ANS Receiver**：接收 Marketplace ANS/SLM 通知，验证商家配置的校验字段，保存原始通知并返回快速确认；后续异步处理。
- **In-World Redemption Gateway**：接收 LSL 核销器请求。未完成可信购买凭证设计前，只允许创建领取会话/候选记录，不得单独授予高价值资产。
- **SKU Catalog**：维护商家、Marketplace ItemID、内部 SKU、Otherlife Asset ID、版本和权益规则。
- **Entitlement Service**：统一执行购买验证、权益判定、幂等授予、待领取、撤销和审计。
- **SL Identity Link**：通过独立、用户确认的绑定流程证明 SL UUID 控制权；UUID 本身不是认证凭证。
- **Asset Delivery**：仅在权益确认后签发短时下载授权；不得把永久 CDN URL 或资产字节放进 LSL 通知。
- **Creator Portal / API（后续）**：创作者注册、权利声明、SKU 映射、商品配置、交付统计和撤销审计。

### 15.3 必须落实的数据模型

至少定义以下实体及迁移：

- merchant_accounts：Otherlife 商家与 SL Merchant 身份关联；
- sl_marketplace_products：Marketplace ItemID、内部 SKU、商家、权限元数据和启停状态；
- asset_catalog：Otherlife 原生资产 ID、版本、哈希、许可范围、下载策略；
- purchase_events：来源通道、交易标识、付款者、接收者、订单行、金额/币种、原始通知摘要和验证状态；
- entitlements：账户/SL UUID 归属、资产版本、授予依据、状态和幂等键；
- pending_entitlements：尚未完成身份绑定的待领取权益；
- identity_links：SL UUID 与 Otherlife 用户的授权绑定、验证时间、撤销状态；
- redemption_attempts：LSL 对象上下文、触摸者线索、challenge/nonce、速率与风控结果；
- audit_events：授予、重复通知、人工处理、退款撤销和争议操作的审计记录。

唯一交易键应使用可信 Marketplace 交易标识（例如 Merchant + TransactionID + Location/订单行）；不得简单使用 SL UUID + SKU 作为唯一购买键，否则会误伤合法重复购买。商品权益是否堆叠、升级或只授予一次，由 SKU 策略定义。

### 15.4 双通道流程

**通道 A：Marketplace ANS/SLM**

1. 商家配置 ANS Processor URL 与专属 Salt Code。
2. Receiver 校验当前 ANS/SLM 请求格式及 X-ANS-Verify-Hash；验证算法和字段以部署时的实际平台文档/真实请求为准，不能混用旧版 ANS/XS 的 VerifyKey 流程。
3. 持久化原始通知，按交易/订单行幂等入队。
4. 核实 Merchant、ItemID、交易类型、PayerKey、ReceiverKey、Location 等字段和礼物订单归属规则。
5. Entitlement Service 按 SKU 映射授予权益；未绑定者进入 Pending Entitlements。

**通道 B：SL 游戏内 LSL 核销**

1. LSL 核销器通过 llHTTPRequest 发起领取会话；llDetectedKey(0) 仅在适用触摸事件上下文读取。
2. 后端记录请求对象、对象 owner、触摸者线索、Shard 等上下文；不能将请求头或脚本自报 UUID 当作密码学认证。
3. 静态 HMAC 密钥不得嵌入分发给买家的脚本并被当作服务端秘密；时间戳不能替代一次性 nonce 和重放防护。
4. 只有在证明可靠的游戏内购买凭证（例如可验证的商家交易/交付记录或经安全评审的等价机制）后，才允许进入权益授予。公开 HTTP 端点收到一次点击，不等于用户购买过商品。
5. 如果暂时无法证明购买事实，通道 B 只能做导流、账号绑定和领取状态查询；不得免费发放资产。

两条通道进入同一个 Entitlement Service。ANS 和 LSL 接收器不得各自维护独立资产所有权逻辑。

### 15.5 身份绑定、待领取与资产下载

- 已绑定 SL UUID：交易核验成功后，授予关联 Otherlife 账户。
- 未绑定：按 SL UUID 保存 Pending Entitlements，不提供可下载资产 URL；用户注册后必须完成一次性、短时、用户确认的 SL 控制权证明。
- 绑定成功时原子消费待领取权益，处理重复绑定、冲突账号、撤销和恢复。
- 下载使用短时签名授权；授权范围限定到具体用户、资产版本和时效。
- 不把 SL 密码、Otherlife 密码或长期 bearer token 放入 LSL、聊天消息或 URL。

### 15.6 安全、权限与争议处理

- Copy/No-Transfer 可作为商品策略降低转送风险，但不能证明购买事实，也不能替代后端交易核验；不得将 No-Transfer 写成所有双端商品的强制平台要求。
- 所有授予操作幂等；重复通知、并发领取、重放、礼物订单、重复购买和绑定竞争必须有自动化测试。
- ANS 通知需验签/校验、限流、原始记录留存、异常告警和重投处理。
- LSL 接口需挑战/响应、一次性 nonce、短时有效期、重放检测、速率限制和攻击面审查；请求头只作辅助上下文。
- 退款、人工撤销、欺诈争议和资产下架必须保留审计记录及申诉流程；撤销权益按已公布条款执行。
- 第三方创作者必须明确授权 Otherlife 版本的托管、分发、下载、复制/转赠规则、更新和撤销；SL Marketplace 上架本身不证明其拥有 glTF 再分发权。

### 15.7 分阶段验收与状态

| 阶段 | 交付 | 通过条件 |
|---|---|---|
| C0 | 平台/政策/字段调查 | ANS 当前格式、通知字段、LSL 请求行为均有官方/实测证据；标明非官方接口风险 |
| C1 | ANS Receiver PoC | 真实测试订单端到端收到、校验、持久化；重复/乱序通知幂等 |
| C2 | SKU 与权益账本 | 商品映射、交易键、重复购买/礼物规则、审计和 Pending Entitlements 通过测试 |
| C3 | SL 身份绑定 | 一次性 challenge、用户确认、过期、重放、撤销和账号冲突测试通过 |
| C4 | LSL 核销安全 PoC | 证明购买凭证来源可信；若不能证明，则明确将游戏内自动发放标为 BLOCKED，只保留引导/查询 |
| C5 | 资产交付闭环 | 授权 glTF 资产可入库、短时授权下载、重复领取/退款撤销按规则工作 |
| C6 | 创作者接入 | 权利声明、SKU 配置、标准脚本、测试沙箱和审计工具齐备后再开放第三方 |

所有阶段使用 VERIFIED / PROPOSED / BLOCKED / REJECTED / DEFERRED。ANS 是非 Linden Lab 官方支持的接口，必须监控变更和可用性；不得承诺秒级 SLA。任何安全门槛未通过，不得以产品演示代替验收。

### 15.8 与当前 M0–M4 的隔离

该商业工作流由 Otherlife 后端/运营服务承担，不应在当前 Viewer M0–M4 中加入 Marketplace 网络请求、支付逻辑、LSL 核销或 glTF 自动发放代码。Viewer 只在未来通过稳定、版本化的 Otherlife 资产目录/账户接口消费已授权资产。当前 M0–M4 继续按既有 PC 任务书执行。


---

## Otherlife 独立世界与世界网络（核心产品决策）

**Otherlife 不采用统一的全球地理地图。每一个用户空间都是一个独立世界（Independent World），多个世界通过世界目录、访问权限和 Gateway 连接，构成世界网络。** 世界之间不需要地理相邻，不共享一个强制的全局坐标系，也不要求使用同一张地形地图。

### 产品原则

1. **一个空间，一个世界。** Resident 私人住宅、森林岛屿、海洋度假空间和 Commercial 城市都是独立世界，拥有自己的边界、地形、环境、季节、场景内容、权限和运行状态。
2. **地图属于世界，不属于平台。** 每个世界可以有自己的局部地图、导航图或地形编辑器；Otherlife 平台不需要一张把所有世界拼接起来的总地图。
3. **世界通过入口连接。** 用户通过世界链接、好友邀请、收藏、传送门或世界目录进入另一个世界。跨世界访问是会话/场景切换，不是沿全球地图行走到相邻岛屿。
4. **世界数据永久保存，运行实例按需生成。** 世界定义、地址、建造成果、资产引用、权限和成员关系持久保存；运行实例可按需加载、休眠、恢复和卸载。无人时释放计算资源，不得删除用户世界或内容。
5. **逻辑独立，基础设施共享。** 每个世界拥有独立的逻辑状态和安全边界，但多个世界可以由共享多租户集群承载，不要求一世界一台物理服务器。

### Resident 与 Commercial

- **Resident** 拥有独立私人世界，可选择 Ocean、Grassland、Forest、Desert、Farmland 等经典景观模板及季节/环境配置，在指定活动和建造区域布置住宅、家具、花园及获授权商品。模板是共享基础资产和生成规则，不是共享的全球地图；用户的世界配置、内容实例、权限和状态必须隔离。
- **Commercial** 拥有独立商业世界，可按权限自由设计地形、道路、建筑、商店、俱乐部、度假村和活动区域。
- **Resident 升级 Commercial** 时保留原世界 ID、地址、场景内容、资产实例、成员关系和访问链接；升级改变权限、编辑工具和资源配额，不要求搬迁重建。

### 世界内部的空间层级

世界可按自身需要设置完整互动区、可探索区和纯景观区。三者的面积比例由世界设计者决定，不设平台统一比例。远景可以使用低精度地形、程序化植被、实例化和 LOD；需要真实移动、碰撞、物理和交互的区域才启用相应实时计算。

### 建议的核心对象

- **WorldDefinition**：持久化世界配置、模板/Seed、局部地形、环境/季节、访问地址和权限策略。
- **WorldContent**：建筑、家具、装饰、商品实例及其持久状态。
- **WorldRuntimeInstance**：按需创建/休眠/恢复/卸载的运行实例。
- **WorldMembership**：用户在世界中的成员身份和角色权限。
- **WorldGateway**：目录解析、访问授权、传送、会话建立和客户端路由。

### 工程验收要求

- 多个世界可在共享集群运行，同时保持数据、权限、对象和通信隔离。
- 世界可独立加载、休眠、恢复和卸载，且卸载不删除用户数据。
- 跨世界访问不依赖全球地图坐标或 SL Region 邻接。
- Resident 升级 Commercial 后保持原 world_id 和原有世界内容。
- 不得把 SL prim/LI 数量直接当作 Otherlife 世界面积、计算成本或资源配额。

本节为产品与目标架构决策，不代表服务端功能已实现；实现状态必须另以 VERIFIED/PROPOSED/BLOCKED 等标签和可复现测试记录。


## Resident 土地改造权与自然环境资源预算（PROPOSED）

Resident 的可使用土地必须提供真实的环境改造权，而不只是家具摆放权。用户可在授权范围内改变地形、植被、道路、水体、建筑和装饰；初始森林、草原、海岸或其他景观是可持续改造的起点。改造结果必须持久化，并在世界休眠、卸载和恢复后保留。

产品与工程必须区分三类空间：
1. **Editable Land**：用户可按权限编辑地形、植被和建筑。
2. **Protected Landscape**：受保护或有限编辑的景观区域。
3. **Background Environment**：不可编辑的视觉背景，可采用 AI 全景图/视频、程序化天空或低成本背景渲染。

环境植被不得简单按每棵树/每株草折算为用户 prim。自动生成植被采用独立 Environment Instances 资源预算；用户创建和管理的对象采用 User World Objects 配额。GPU Instancing、LOD、Impostor 和合并网格用于降低渲染开销，但不代表实例没有 GPU、显存、物理或存储成本。

即使树木通过 GPU Instancing 批量绘制，也必须保留稳定实例 ID 和可编辑数据，使用户能够在权限范围内单独选择、种植、移动、移除和替换植被，并持久化变更。远景只有在不可编辑且不需要真实探索/视差时才可使用全景背景；可改造土地中的近景与中景必须保持真实空间关系。

详细架构约束、权限边界、数据模型和验收要求见 [Otherlife 核心系统架构规范](OTHERLIFE_CORE_ARCHITECTURE_SPEC.md) 第 17 节。


### 创作者优先的 Background Environment（PROPOSED）

Otherlife 的定位是用户创造并持续发展的世界，不是平台包办内容。背景全景图/视频必须是用户可创作、导入、替换、移除、保存、版本化和按权限分享的环境资产，而不能成为只能从平台固定模板中选择的封闭背景库。

- 平台可提供默认示例和基础素材，但用户可导入自己制作或合法获得的全景图/360°视频。
- 用户可使用外部 AI 工具或未来 Otherlife 创作工具生成背景；AI 是可选创作手段，不是唯一渠道或运行依赖。
- 提供预览、方向/地平线调整、循环区间、播放速度、色调等基础设置；更高级的图层组合和 AI 创作工具分阶段开发。
- 替换背景不得影响用户可改造土地中的地形、植被、建筑和物品。
- 环境资产保留作者、来源、许可、版本和共享权限；未来可支持创作者发布与交易。
- Runtime 通过统一 Environment Asset Package/接口加载资源，不绑定单一 AI 服务商或单一媒体格式。

MVP 优先交付用户上传、预览、调整和自由替换；随后再增加 AI 生成接入、环境编辑器、协作创作和创作者市场。AI 生成内容须通过全景投影、接缝、时间稳定性、循环和性能验证。背景仍是不可交互的视觉层，不可替代真实可编辑土地。

详细产品原则和验收要求见 `OTHERLIFE_CORE_ARCHITECTURE_SPEC.md` 第 17.8–17.9 节。


### Otherlife 客户端性能预算与大型世界渲染（PROPOSED）

Otherlife 的世界可以远大于 SL 用户入口所在的小块土地，但世界面积不得线性转化为客户端渲染负担。Viewer 必须按视点与可见性分区加载，使用 LOD/HLOD、视锥剔除、GPU Instancing、远景简化、缓存上限和自适应质量控制。SL 场景与 Otherlife 场景保持独立数据和生命周期，尽可能共用 Viewer 图形基础设施，不把 Otherlife 内容转换为 SL Prim。

性能预算按低/中/高设备分档，并以同一 Viewer 的 SL-only 基线计算 Otherlife 增量开销。首轮暂定目标分别为 30/45/60 FPS；对应增量预算、三角形、Draw Calls、显存、Avatar 和测试口径均以 [Otherlife 客户端性能预算与大型世界渲染规范](OTHERLIFE_CLIENT_PERFORMANCE_BUDGET.md) 为准。所有数字都是待真实设备校准的工程假设，不是当前性能声明或 SLA。

必须建立 Ocean、Forest、Commercial City、Avatar Gathering、Streaming Stress、Long Session 和 Enter/Exit Recovery 基准测试；性能仪表化、按需加载、资源释放和低档回退属于发布前验收项。详细规则见独立性能规范。


---

## 补充：Otherlife 的 LSL 兼容运行时（PROPOSED）

Otherlife 的长期规划应包含一个独立的 LSL Compatibility Runtime，使经授权的 SL 脚本内容能够在 Otherlife 世界内运行。此能力属于未来阶段，不属于当前 PC Viewer M0–M4 已实现范围。

### 架构原则

- LSL 在 Otherlife 服务端沙箱中运行，不要求 SL Region 持续在线；SL 原生会话仍由 SL 自身权威管理。
- Otherlife 原生交互继续采用 Otherlife Interaction API；LSL 兼容层是可选迁移/互操作能力，不把 Otherlife 新内容绑定到 SL。
- 兼容层至少包含语言/字节码前端、脚本 VM、LSL API 适配层、Otherlife 对象/Avatar/物理/权限适配器、资源治理与兼容测试框架。
- 不承诺完整兼容。API 逐项标记支持、部分支持、不支持或因安全原因禁用；优先验证互动家具、Sit、动画、菜单、Linkset 和多人姿势。
- LSL 脚本只看到稳定的局部坐标与单位语义；Otherlife 独立维护世界坐标和显示坐标。空间映射比例不得放大脚本单位、家具尺寸、Avatar 身高或 SitTarget 相对位置。
- 脚本运行必须有多租户隔离、CPU/内存/事件/网络/对象操作配额、最小权限、审计、暂停和撤销机制；不得访问宿主文件系统、秘密或任意内部服务。
- 脚本兼容不授予模型、贴图、动画、脚本等资产的跨平台复制或分发权，必须分别验证许可。

### 实施顺序

先盘点 LSL 函数和真实家具脚本样本，再做语言核心 PoC、对象 API PoC、单人家具 PoC、多人 AVsitter 工作流 PoC，最后按需求扩展世界服务 API。所有结果必须可复现，不能将规划写成已实现能力。

此路线与当前 Viewer M0–M4 分离；完整兼容性任务须在后续 Otherlife Runtime 里程碑立项。
