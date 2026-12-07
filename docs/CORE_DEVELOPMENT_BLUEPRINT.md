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

### 5.4 私有 4m × 4m 地块与 Agent Anchor（强制产品规则）

每个进入 HybridWorld 的用户，其 SL 原生 Agent 固定驻留在自己所属 Group 的 4m × 4m 私有地块中心。HybridWorld 的 WASD/方向键只驱动独立房间坐标 `(x, y, z, yaw))，并通过 Otherlife WebSocket 同步给同一房间成员；绝不将里世界位移映射为 SL Agent 位移。

因此，A Group 用户即使在里世界行走 100m 或更远，SL 真身仍停留在 A Group 的私有锚点，不会跨入 B Group 地块。用户只有显式点击“退出 HybridWorld”后才恢复 SL 原生移动，并可从锚点按 SL 规则正常走出 A Group 地块。

实现必须覆盖键盘以外的自动驾驶、游戏控制器、外部动作标志、飞行、移动 HUD、Sit/Unsit、Teleport、Region 切换和服务端位置校正；同时维持 SL AgentUpdate/心跳、聊天、好友、外观与资产更新。客户端不能覆盖 SL 服务端权威，也不能阻止服务端或获授权脚本强制移动；发生锚点漂移或会话边界事件时必须安全退出/恢复。该规则是目标架构，当前实现状态以 Viewer 分支代码和验收证据为准。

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
