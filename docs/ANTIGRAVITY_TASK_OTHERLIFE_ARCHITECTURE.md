# Antigravity 执行任务：Otherlife 核心架构落地与可行性验证

> 任务类型：架构文档 + 技术调查 + 可运行 PoC 规划
> 关联基线：[OTHERLIFE_CORE_ARCHITECTURE_SPEC.md](OTHERLIFE_CORE_ARCHITECTURE_SPEC.md)
> 当前仓库：SL-Miniature-Viewer
> 执行原则：先核实、后实现；不把目标架构写成既成事实。

## 目标

把 Otherlife 双模客户端、身份绑定、SL 土地权限、跨世界 Avatar/家具兼容、Web/PWA、PC Companion 与手机 WebGPU 路线拆解为可验证工程任务。当前优先完成文档/源码审计和 PC 端可行性验证；移动端及土地自动化不属于当前 M0–M4 交付。

## 第 0 步：建立事实基线

1. 读取 README、ARCHITECTURE、CORE_DEVELOPMENT_BLUEPRINT、SOURCE_INVESTIGATION 和当前 M0–M4 任务书。
2. 固定 SL Viewer 上游 commit、当前 fork HEAD、构建环境和所有实验分支。
3. 将每条需求标记 VERIFIED / PROPOSED / BLOCKED / REJECTED / DEFERRED。
4. 不覆盖用户未提交更改；不直接向上游仓库推送。
5. 输出 docs/OTHERLIFE_FEASIBILITY_AUDIT.md，逐项记录：设计主张、证据、官方/源码位置、最小实验、风险、结论和下一步。

## 第 1 步：双模 Viewer 生命周期

重点核查：
- LLStartUp、登录状态机、gAgent、gAgent.getRegion()、LLViewerRegion、资产系统、环境系统、主循环、相机和渲染初始化的依赖链；
- 哪些模块可在没有 SL 会话时独立启动，哪些模块会在 Standalone 模式解引用 SL 状态；
- 是否可以通过模块化 Runtime 避免 Dummy Region；若仍评估 Dummy Region，必须列出所有必需不变量和失败路径；
- 从 Hybrid 退出 SL 会话后原地切 Standalone 是否可行，还是必须重启/重新初始化。

交付：
- 生命周期图；
- 必需 SL 服务依赖清单；
- Standalone 最小启动原型方案；
- 进入、退出、异常恢复测试矩阵。

禁止：
- 先创建 Dummy Region 再用空指针补丁掩盖依赖；
- 为 Standalone 伪造 SL 登录、Region 或 Agent 状态；
- 未完成依赖审计就宣称“完全不连接 SL”。

## 第 2 步：SL 身份绑定与 LSL 控制器

核查目标 SL 平台当前支持的 LSL 函数、HTTP 请求权限、脚本所有权要求、URL 生命周期、Parcel Pass List 权限和速率限制。所有结论附官方文档链接及测试日期。

实现 PoC 前必须定义：
- challenge 生成/过期/一次性消费；
- 暴力尝试、重放、并发消费、请求伪造和终端撤销；
- 用户二次确认、解绑和审计；
- LSL 请求失败、URL 失效、脚本重置和服务端不可用时的安全降级。

特别验证：
- llDetectedKey(0) 只能在合适的检测事件上下文使用；
- 不能把客户端传来的 UUID 当成服务端已认证身份；
- 6 位码必须有严格限流；评估更高熵 challenge；
- LSL 不接触 SL 密码或 Otherlife 房间明文密码。

## 第 3 步：Parcel、LI 与对象管理

逐条核实 Mainland 与 Private Estate 差异、Parcel 最小切分面积、同 Region LI 计量、owner/group/deed 行为、跨 Parcel 可见/聊天设置，以及 LSL Pass List/Eject/Return API 的实际能力。

重点纠正潜在误区：
- Parcel area 不等于可自由分配的固定 LI 预算；
- 同一所有者/群组是否共享 LI 必须按实际土地类型和平台规则确认；
- 计数函数不能自动给出“最新超额对象”的 UUID；
- 不允许没有权限证明就执行 Return/Eject/Pass List Reset；
- Sit 不构成安全边界。

交付权限矩阵和真实测试 Parcel 方案。先做只读监控 + 告警，再考虑自动退回。任何自动化都要有房主停用开关、审计和恢复策略。

## 第 4 步：SL 资产合规与跨端替身

将资产分为：
1. SL Viewer 会话内由 SL 服务提供并按平台规则使用的资产；
2. Otherlife 自有资产；
3. 创作者明确授权给 Otherlife 的资产；
4. 未授权或权利状态不明的资产。

定义每类资产可在哪个进程、设备、CDN 和用户范围内出现。默认禁止把 SL 资产字节、私有缓存、可重建衍生数据或未授权 UUID 清单转发到 Otherlife 服务或独立端。

验证：
- Viewer 内部显示 SL Avatar 与将其资产发送到其他端是两种不同操作；
- 原生替身必须来自用户自有或明确授权的 Otherlife 资产；
- Linkset/AVsitter 只先验证本地 Viewer 表现，不复制到独立世界；
- AO UUID 本地播放不等于跨客户端动画同步。

## 第 5 步：PC Companion / Headless 可行性

按顺序测试：
1. Viewer 正常运行 + 本地 IPC；
2. Viewer 最小化/隐藏窗口；
3. 保留图形上下文但停止呈现；
4. 评估网络、Avatar、动画和资产处理是否依赖渲染线程或 GPU 资源；
5. 只有证据支持时才做真正 headless。

每个阶段测量 CPU、GPU、内存、功耗代理指标、SL 会话稳定性、断线重连和热耗。关闭 SwapChain 不得直接等同于 0 GPU 或无头运行。

手机端只接收允许的 Otherlife 状态和自有/授权资产；不建立“把 SL 资产解密后推给手机”的实现路径。

## 第 6 步：Web/PWA 与移动端协议

只定义独立 Otherlife 协议：
- 版本协商、认证、房间成员资格；
- Presence、Transform、MotionState、交互事件；
- 自有/授权资产 manifest 与内容哈希；
- 序列号、时间戳、重连、乱序、背压和速率限制。

WebGPU 必须做能力检测与 WebGL/低画质降级。对 20–30Hz、帧大小、同房人数和带宽只设基准目标，不写成 SLA，除非压测支持。

## 第 7 步：交付要求

至少新增/更新：
- docs/OTHERLIFE_FEASIBILITY_AUDIT.md
- docs/OTHERLIFE_INTERFACE_CONTRACTS.md（身份、房间、状态同步和资产目录接口）
- docs/TEST_MATRIX_OTHERLIFE.md
- 更新 README 和架构文档的索引/状态。

所有 PoC 必须包含：
- 代码位置、构建命令、环境版本；
- 可复现步骤、日志和截图；
- 失败用例和已知限制；
- 对应决策状态标签。

**不得把文档完成当作功能完成。不得把单客户端模拟当作多人同步通过。不得把隐藏窗口当作 Headless 通过。不得把内存清零当作资产防复制或合规证明。**
