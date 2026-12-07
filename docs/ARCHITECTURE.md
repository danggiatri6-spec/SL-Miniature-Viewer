# SL Hybrid World Viewer — 系统架构设计

## 1. 总体分层架构

系统严格划分为 SL 原生权威层、自研里世界层，以及两者之间的表现层适配器。**严禁 SL 系统与自研世界争夺同一个权威角色坐标。**

```text
+-------------------------------------------------------------------+
|                       SL Hybrid World Viewer                      |
+---------------------------------+---------------------------------+
| [SL 原生层 - 权威状态]            | [自研里世界层 - 独立空间]        |
| - 登录 / Session / AgentUpdate  | - 本地/CDN glTF 3D 世界加载      |
| - 好友 / IM / 群组 / 原生背包    | - 独立重力与碰撞（后期评估 Jolt）|
| - Avatar 资产 / Bento / 附件    | - WebSocket 多人坐标与状态同步   |
+----------------+----------------+----------------+----------------+
                 |                                 |
                 v                                 v
+-------------------------------------------------------------------+
|             Avatar Presentation Adapter（表现层适配）              |
| - 双坐标维护：sl_transform（SL 权威状态）与 world_transform（显示） |
| - 对象级渲染过滤：保留 Avatar、附件与 HUD，隐藏指定 SL 环境内容     |
| - 动画协调：保留经验证的 Bento/AO，映射本地移动语义状态             |
+-------------------------------------------------------------------+
```

这是逻辑架构图，不代表当前 Viewer 已有上述模块或接口。实际挂载点必须由 `docs/SOURCE_INVESTIGATION.md` 根据指定上游 commit 确认。

## 2. 核心数据结构：双坐标模型

客户端不得直接覆盖 `LLVOAvatar` 的 SL 服务端权威位置（例如常被讨论的 `mPositionRegion`；字段是否存在、语义及访问路径须以目标源码为准）。为每个进入里世界的角色维护独立表现状态：

```cpp
struct HybridTransform {
    LLVector3    position;
    LLQuaternion rotation;
};

struct AvatarWorldState {
    LLUUID          avatar_id;
    HybridTransform sl_transform;         // SL 会话中的权威位置/朝向快照
    HybridTransform world_transform;      // 里世界本地物理或同步服驱动的显示位置
    bool            use_world_transform;
    bool            sl_presence_valid;
};
```

**继承约束**：

- 启用 `use_world_transform` 时，角色本体骨架、Rigged Mesh 身体/服装、非 Rigged 头发/饰品及其他挂载附件，必须统一继承正确的表现变换。
- HUD 附件应保持原有屏幕空间行为，不应跟随世界空间位移；其实际渲染分类须由源码确认。
- 不能只修改 Avatar 根节点后就假设所有附件、阴影、名牌、相机和选取射线自动正确。

## 3. 渲染过滤机制（防止附件丢失）

Second Life 的 Mesh 服装、头发、鞋子与饰品通常以附件对象形式挂载，但它们可能经过不同的对象更新、Drawable、Rigged Mesh、透明材质、PBR/glTF 或绘制池路径。不能预先断言所有附件都经过某一个 DrawPool，也不能把未经验证的接口当作稳定 API。

里世界模式（例如概念标志 `gHybridWorldEnabled`）启用时，目标行为是**对象级过滤**，而不是粗暴关闭通用物体渲染池。

目标分类：

**按策略隐藏**
- SL 原生 Terrain；
- SL Water；
- SL Sky/Clouds/环境背景；
- 未挂载在 Avatar 上的普通 SL 世界物体。

**按策略保留**
1. `LLVOAvatar` 本体；
2. 所有确实归属于有效 Avatar 的附件对象，包括 Rigged、Unrigged、Alpha、PBR/glTF 等路径；
3. HUD 附件；
4. 本地加载的 Otherlife 场景节点。

上面列出的类名、方法名和绘制池名称均为调查关键词，不构成已验证的过滤接口。必须检查 Child Prim、链接对象、附件 Drawable、阴影、名牌、粒子及特殊渲染路径。空间八叉树、可见性剔除和对象生命周期更新不得因隐藏绘制而停止。

## 4. 锚点大厅（Anchor Session）机制

锚点大厅不是特定面积的地块，而是用于维持 SL 会话和尝试让参与者互相加载 Avatar 外观的 SL 会话空间。

1. 玩家进入里世界前，可由用户选择传送或驻留至指定 SL 锚点区域；不得假设 Viewer 可以在所有情况下自动传送。
2. 锚点内为玩家分配分散的驻留坐标，避免精确重叠；具体距离与人数须根据 SL 实际 Avatar 更新、可见范围和区域负载测试确定。
3. 进入里世界后，本地移动输入与 SL Agent 移动输入之间必须有明确策略。若 SL 角色保持锚点，仍须保持 SL 会话、网络服务循环、聊天和外观更新正常；不能简单停止 Viewer 网络循环。
4. **降级策略**：检测到 SL 连接断开、用户离开锚点会话或本地 Avatar 实例失效时，将对应 Otherlife 表现标记为离线/不可见，并清理其临时状态，避免幽灵角色。
5. 同一 Region 不代表任意距离的玩家都能收到完整 Avatar 更新；必须实测 SL 可见性和更新范围。

### 4.1 私有地块 Agent 锚定与独立里世界移动（核心安全约束）

HybridWorld 的默认安全模型不是让 SL Agent 跟随里世界角色移动，而是将两者彻底分离：

- **SL Agent Anchor**：进入 HybridWorld 时，记录当前用户在其专属 SL 私有地块（目标尺寸 4m × 4m）中心的 SL 世界坐标与朝向，作为本次会话的固定锚点。进入成功后，原生 SL Agent 保持在该锚点，不参与里世界移动。
- **HybridWorld Locomotion**：W/A/S/D、方向键、跳跃、奔跑和转向只更新 `HybridWorldCharacterController` 的房间局部 `(x, y, z, yaw)`。该变换只进入里世界表现与 WebSocket 房间同步，不得调用 SL 的 `gAgent.moveAt/moveLeft/moveUp/yaw` 等原生移动接口，也不得写回 SL Agent 权威坐标。
- **跨租户边界安全**：玩家即使在里世界移动数百米，SL 原生 Agent 仍停留在自己的 A Group 锚点，不会因里世界坐标变化而踏入相邻 B Group 地块。其他租户的安全边界不依赖客户端隐藏物体或碰撞体。
- **显式退出**：只有用户明确执行“退出 HybridWorld”后，Viewer 才解除 Agent 锚定并恢复 SL 原生移动输入。退出时 Agent 从锚点继续处于 SL 表世界，之后用户可按 SL 正常规则步行离开自己的地块进入 B Group。进入失败、断线和异常清理必须有单独的 fail-safe 恢复路径，不能把故障恢复伪装成正常移动。
- **锚点快照**：至少记录 Region 身份、全局位置、局部位置与朝向；不能只保存 4m 地块中心的二维坐标。Region 切换、Teleport、Sit/Unsit、Agent Avatar 重建或服务端强制移动都必须检测并定义处理策略。
- **原生移动源隔离**：不仅拦截键盘，还必须审计并在 HybridWorld Active 时处理鼠标/相机控制、自动驾驶、游戏控制器、外部动作标志、飞行/跳跃、Sit/Unsit、移动 HUD、脚本控制、Teleport 和服务端位置校正。不能允许这些路径把锚点静默改成其他位置。
- **AgentUpdate 约束**：HybridWorld 不得伪造 SL 网络协议或篡改服务端权威状态。应阻止本地移动控制标志驱动 Agent 位移，并验证正常 AgentUpdate/心跳、聊天、好友、外观和资产更新仍持续工作。客户端锚定不能对抗 SL 服务端或获授权脚本主动施加的传送/强制移动；检测到这种情况时应停止里世界会话并进入明确恢复流程，而不是宣称绝对不可移动。
- **视觉表现分离**：SL Agent 的锚点位置是会话/网络位置；里世界 Avatar 的显示位置来自 `world_transform`。最终 `presentation_transform` 只能用于渲染表现，不能回写 Agent 或 SL Avatar 的服务端位置。相机、名牌、附件、阴影和拾取必须按各自坐标域验证。

**验收标准**：

1. 进入 HybridWorld 后，SL Agent 在自己的 4m × 4m 私有地块中心稳定驻留。
2. 连续在里世界移动至少 100m，转向、跳跃、奔跑并与其他客户端同步；SL Agent 的 Region 与全局坐标不因这些操作改变。
3. 两个相邻 Group Land 的双客户端测试中，A 用户里世界移动不会使 SL Agent 进入 B 用户地块。
4. 聊天、IM、好友、外观更新和 Viewer 心跳仍正常；SL Agent 不因保持锚定而断线。
5. 明确点击退出后，原生移动恢复，用户可从 A 地块中心正常步行跨入 B 地块。
6. 自动驾驶、游戏控制器、移动 HUD、Sit/Unsit、Teleport、断线、Region 切换和服务端强制移动逐项验证；未验证的控制源必须标为不兼容或触发安全退出。

这是目标架构与验收门槛，不代表当前 Viewer 已实现 Agent 锚定。当前代码只具备独立 HybridWorld 角色控制器和部分键盘输入隔离。

## 5. 动画与同步协议（阶段 4 草案）

### 5.1 动画分层策略

- **Bento 面部/手指/眼神**：目标是保留 SL 原生驱动，必须验证动画更新和表现坐标适配不会破坏关节矩阵。
- **站姿/坐姿/舞蹈（AO）**：优先保留 SL 原生状态；AO 的本地播放与对其他 Viewer 的可见性不可混为一谈。
- **位移类动作（Walk / Run / Jump / Fall）**：本地控制器产生语义状态，客户端映射到可用动画。不能假设本地 AO 或动画 UUID 会自动复制到其他 SL 用户。

### 5.2 WebSocket 同步报文结构（不传输 SL 资产）

第一版同步服只交换里世界所需的轻量状态，不传输 SL 资产文件：

```json
{
  "world_id": "otherlife_hub_001",
  "session_id": "session_example",
  "avatar_id": "00000000-0000-0000-0000-000000000000",
  "sequence": 1258,
  "timestamp_ms": 1796569200000,
  "position": [120.5, 38.2, 6.0],
  "rotation": [0.0, 0.0, 0.0, 1.0],
  "motion_state": "walk",
  "grounded": true
}
```

服务端应校验会话绑定、世界成员资格、序列号和移动边界。客户端不能自行决定可信的奖励、货币或任务完成状态。同步协议不应携带 SL 资产内容或未经授权的资产标识映射。

## 6. 与 Otherlife 产品和 UVW 长期平台的解耦原则

- **身份映射**：未来可允许玩家将 SL UUID 与独立 Otherlife 账号绑定；必须由用户明确授权，并遵守隐私与平台规则。SL UUID 不等于可直接复用的 SL 登录凭证。
- **Otherlife 产品数据**：账号、好友关系、活动、世界内容、进度与产品资产由 Otherlife 自有服务管理。Otherlife 是面向用户的过渡产品，应逐步具备不依赖 SL 的独立运营能力。
- **UVW 平台边界**：UVW 是面向 2030 年及以后的通用虚拟世界技术平台，不是 Otherlife 的产品业务层，也不是本仓库的子模块。Otherlife 可以逐步采用成熟的 UVW Runtime 能力，但 UVW 不应永久依赖 SL 内部数据结构，也不应只服务于 Otherlife。
- **客户端隔离**：Viewer 内的里世界模块目标上以独立子目录（例如 `indra/newview/hybridworld/`）封装，通过尽量少的 Hook 接入上游 Viewer。该路径仅为建议目录，须结合实际构建系统确认。
- **独立资产体系**：未来纯 Otherlife 客户端必须使用自有 Avatar/服装资产，或取得创作者明确授权；不得假设 SL Inventory 可自动迁移。

## 7. 技术风险与验证门槛

1. SL 服务器位置更新可能覆盖或校正本地移动表现；需保留双坐标并测试回弹。
2. Rigged Mesh、非 Rigged 附件、HUD、阴影、名牌、透明材质和 PBR/glTF 可能使用不同渲染路径。
3. 相机、拾取、坐姿、触摸、编辑、传送和聊天范围可能仍使用 SL 坐标。里世界模式必须明确哪些交互禁用、映射或保留。
4. SL Avatar 可见范围、Region 人数和更新策略不能从 Parcel 面积推断。
5. SL 资产缓存与 Viewer 原生工作方式须与本项目不导出/不转发资产的要求区分；不得通过项目代码绕过资产权限。
6. 修改版 Viewer 的分发与运行须符合当时有效的 Linden Lab 第三方 Viewer 政策、服务条款和开源许可要求。



## 8. Otherlife 与 UVW 的长期产品/平台关系

本项目必须遵循仓库战略基线 [Otherlife 与 UVW 战略定位](OTHERLIFE_UVW_STRATEGIC_POSITIONING.md)。

### 8.1 三个系统的定位

- **Second Life**：现有虚拟生活与成熟生态，提供当前阶段的原生身份、社交、Avatar、创作者和内容能力。
- **Otherlife**：连接现有 SL 生态与下一代虚拟世界体验的过渡产品，面向用户提供新世界、活动、互动和逐步独立的社交/内容服务。
- **UVW**：面向 2030 年及以后的长期通用虚拟世界技术平台，提供可复用的 Avatar、World Runtime、Renderer、Physics、Animation、Networking 和创作基础设施。

**Otherlife 是产品，UVW 是平台。** Otherlife 可以是 SL 与 UVW 之间的衔接产品，但不是 UVW 的唯一产品；UVW 不得被短期 SL 迁移需求绑架。

### 8.2 本仓库与两个项目的边界

- 本仓库实现 SL Viewer 侧的会话、Avatar 表现、渲染过滤、坐标隔离和接入适配。
- Otherlife 负责用户产品、独立账号/社交/活动/内容服务和过渡体验。
- UVW 负责长期可复用的世界技术，不负责 Otherlife 专属账号、经济或产品业务。
- SL Adapter、Otherlife 服务和 UVW Runtime 之间必须通过稳定、版本化的契约连接，不得直接共享临时内部结构或复制源码。
- UVW 的 Canonical Avatar 应保持独立；SL Avatar 通过适配层呈现，不要求 UVW 永久采用 SL 骨架、材质、资产标识或网络协议。

### 8.3 分阶段演进

1. **SL 接入与过渡原型**：验证完整 SL Avatar 表现、独立新世界场景、双坐标隔离、本地移动、多人可见和可恢复回退。
2. **Otherlife 独立成长**：建立自己的账号、好友、活动、内容与创作者服务；支持没有 SL 账号的新用户；逐步减少 SL 运行依赖。
3. **UVW 长期平台化**：UVW Runtime 能独立运行并服务多个产品；Otherlife 按成熟度逐步采用其模块，不进行未经验证的一次性强制切换。

### 8.4 数据和资产边界

- SL UUID 只能在用户授权后作为外部关联标识，不是 SL 登录凭证。
- SL 创作者资产不得未经授权提取、复制、持久化、上传、分发或转发。
- Otherlife 自有账号、社交、活动和世界数据由 Otherlife 服务管理。
- UVW 只定义通用技术和资产标准，不拥有某个产品的专属用户业务数据。
- SL 会话坐标、Otherlife 产品世界坐标和 UVW Runtime 世界坐标必须分离，并通过明确适配转换。

### 8.5 架构决策优先级

当短期产品速度与长期平台独立性冲突时，优先采用适配器和版本化接口隔离，而不是将 SL 或临时引擎的内部结构写入 UVW 核心。所有阶段以可复现的构建、测试和运行验收为准；2030 是长期设计目标，不是功能已经完成或交付日期的声明。


## 9. 完整产品与技术规划基线

本架构必须与 [核心规划总纲](CORE_DEVELOPMENT_BLUEPRINT.md) 一致。总纲对 SL 底座、Otherlife 世界层、UVW 长期平台、PC 优先边界、锚点会话、脚本/HUD 兼容、互动家具、服务端和商业/合规风险作出完整约束。

### 9.1 目标架构的补充约束

- 将 `sl_transform`、`world_transform` 与最终应用的 `presentation_transform` 分开建模；表现变换只能进入渲染/表现路径，不得写回 SL 权威位置。
- 渲染过滤以对象归属和生命周期为准，不以 DrawPool 名称作为 Avatar/附件分类依据。
- 隐藏天空几何时继续维护环境光、EEP、IBL 和反射数据；二者必须分别测试。
- 对空间树、视锥剔除、LOD、阴影、名牌、相机和拾取逐项审计双坐标影响。
- 本地 glTF 场景必须有独立 owner/lifecycle；材质支持不能代替场景加载器。
- HUD 保持 Viewer 原有屏幕空间流程；不假设其所有脚本/服务器交互都能自动适配 Otherlife 坐标。

### 9.2 Anchor Session 的真实性约束

锚点大厅用于保持 SL 会话并尝试维持参与者之间的 Avatar 网络可见性，不保证同 Region 任意距离都能收到完整 Avatar 更新。Sit 也不等于所有移动 HUD 或第三方脚本被禁用。距离、人数、附件完整性、座位稳定性和更新频率必须用至少两个真实账号测量。

### 9.3 Otherlife 运行时和脚本

MVP 使用受限的预设交互组件与 JSON Schema；后续再评估 Luau 或 QuickJS/TypeScript 沙箱。SL 场景脚本仍属于 SL 原生世界；Otherlife 不依赖 LSL 来驱动自有场景。互动家具采用 Otherlife 自有 Pose Slot 和经授权的动画/骨架映射，不假设任意 SL 动画 HUD 可以无条件跨世界复用。

### 9.4 PC 优先与长期移动端

当前 M0–M4 仅针对 PC。移动端冻结，不影响协议/资产标准未来可扩展性。未来移动端定位为 Otherlife 原生客户端，使用自有或明确获授权的低面数 Avatar 资产，与 PC 共用 Otherlife 服务；这不是当前 Viewer 的移植任务。

### 9.5 不可作为既定事实的容量和可靠性承诺

“单包小于 150 字节”“2 核 4G 支持数百人”“100% 原子回退”等只能作为实验目标，必须经过协议测量、负载测试和故障注入验证后才能对外声明。未经测试不得写成保证。
