# HybridWorld / UVW 后端开发架构（Backend Development Architecture）

> **定位**：`sl-hybrid-viewer` 作为 Second Life（SL）引流与体验桥接端，其后端（`otherlife_sync` 演进体系）从第一天起即按 **UVW 独立 VR 平台** 的通用开放标准设计，**完全解耦 SL 私有格式与 Linden Lab 服务端**，确保房间数据、资产、权限与实时同步协议可 100% 无缝迁移至 UVW。

---

## 1. 总体分层架构

```text
+-------------------------------------------------------------------+
|                        客户端 (Clients)                            |
|   [SL Hybrid Viewer (C++)]         [未来 UVW 独立 VR 客户端]       |
+-------------+------------------------------+----------------------+
              | HTTPS (REST + 资产)           | WSS (WebSocket 实时同步)
              v                              v
+-----------------------------+  +----------------------------------+
|    CDN / 对象存储 (静态资产) |  |     API & 实时网关 (Nginx/Caddy) |
|  - .glb / glTF 2.0 房间/家具 |  +----------------+-----------------+
|  - .ktx2 压缩贴图            |                   |
|  - .r32 256x256 地形高度图   |       +-----------+-----------+
|  - 房间音频 / 独立音乐流     |       |                       |
+-----------------------------+       v                       v
                         +-----------------+       +------------------+
                         |  Room & Auth    |       |  Realtime Sync   |
                         |  REST API 服务   |       |  WebSocket 服务  |
                         |  (FastAPI/Go)   |       | (扩展server.py)  |
                         +--------+--------+       +--------+---------+
                                  |                         |
                                  +------------+------------+
                                               |
                         +---------------------v--------------------+
                         |            数据与缓存层                    |
                         |  - PostgreSQL (用户/房间/白名单/家具/地形) |
                         |  - Redis (在线状态 / 房间广播 / 临时Token)  |
                         +------------------------------------------+
```

---

## 2. 核心设计原则

1. **后端零渲染、零 SL 物理计算**：服务端只管理身份鉴权、房间准入、状态同步、对象元数据与资产分发；3D 渲染与局部碰撞均在客户端本地完成。
2. **UVW 开放标准**：
   - 模型与场景：`glTF 2.0` / `.glb`（支持 Draco 几何压缩与 KTX2/BasisU 贴图压缩）；
   - 植被与大场景：客户端走 GPU Instancing，服务端仅存储共享 `asset_id` 与实例变换矩阵；
   - 地形：兼容 OpenSim 风格的 `256×256` 浮点高度图（`.r32` / `.raw`）。
3. **合规与版权边界**：不从 SL 本地缓存提取/导出他人资产；SL 物体兼容仅在 `sl-hybrid-viewer` 内存白名单层叠加渲染，不进入 UVW 通用资产库。

---

## 3. 四大核心服务模块

### 3.1 身份鉴权与准入服务（Auth & ACL Service）
- **统一用户映射**：将 SL `avatar_uuid` / `avatar_name` 映射到统一的 `uvw_user_id`（未来可直接绑定 UVW 独立账号）。
- **短时会话 Token**：客户端进入 HybridWorld 前获取 `session_token`，WebSocket `join` 时强校验 Token，避免客户端伪造身份。
- **房间准入模式（`world_id` ACL）**：
  - `public`：公开引流/展示房间；
  - `whitelist`：仅房主授权列表内的用户可加入；
  - `password` / `invite_code`：房间口令或一次性邀请码；
  - `knock`：房主在线审批进入。

### 3.2 实时同步服务（Realtime Sync Service）
基于现有原型 [`services/otherlife_sync/server.py`](../services/otherlife_sync/server.py) 演进（WSS 协议）：
- **房间生命周期**：`join`（携带 `token` + `world_id`）、`leave`、`kick`、`peer_remove`。
- **人物与动作同步**：`state_update`（位置 `x,y,z`、朝向 `yaw`、移动/飞行态 `walk/run/fly/jump`、动作状态）。
- **房间独立音乐同步（P2）**：`audio_state`（`audio_url`、`playing`、`seek_ms`、`volume`、`server_timestamp`），进入里世界时客户端静音 SL Parcel Audio 并改播房间独立音频。
- **房间私密聊天**：`room_chat` 经 WebSocket 房内广播，不走 SL Nearby Chat，防止同区/邻地块泄露。
- **建造与地形增量（P4）**：
  - `object_upsert` / `object_delete`（配合拦截 SL `Ctrl+B` 建造菜单，同步 `instance_id`、`asset_id` 与 Transform）；
  - `terrain_brush`（`256×256` 高度图局部修改增量同步）。

### 3.3 房间与资产管理服务（Room & Asset REST API）
- `GET /rooms/{world_id}`：获取房间基础场景、海平面高度、天空盒/IBL 光照预设、默认音乐及权限配置。
- `GET /rooms/{world_id}/objects`：拉取房间内已摆放的物体实例清单（仅 `asset_id` + Transform JSON）。
- `POST /assets/upload-url`：为创作者/房主签发对象存储直传签名，大文件不经业务服务器中转。

### 3.4 静态资产与 CDN 层（成本控制关键）
- **存储选型**：Cloudflare R2 / AWS S3 / 阿里云 OSS + CDN（优先 R2 以降低出网流量成本）。
- **本地缓存与实例化**：客户端按 `asset_hash`（SHA-256）在本地磁盘缓存已下载的 `.glb`/`.ktx2`/音频文件，二次进房零 CDN 流量；同房间重复摆放家具只增加 JSON 实例坐标，不重复传输模型文件。
- **容量治理**：为每个房间配置 `max_objects` 与 `max_asset_mb` 上限，兼顾客户端帧率与带宽成本。

---

## 4. 核心数据模型（PostgreSQL / SQLite）

| 表名 | 核心字段 | 说明 |
| :--- | :--- | :--- |
| `users` | `uvw_user_id`, `sl_avatar_uuid` (unique), `display_name`, `created_at` | SL 与 UVW 统一用户映射 |
| `worlds` | `world_id`, `owner_id`, `title`, `access_mode`, `password_hash`, `max_objects`, `max_asset_mb`, `sea_level`, `ibl_preset`, `terrain_r32_url` | 里世界房间主配置 |
| `world_acl` | `world_id`, `user_id`, `role` (`owner`/`editor`/`guest`), `expires_at` | 房间访问白名单 |
| `assets` | `asset_id`, `creator_id`, `type` (`scene`/`prop`/`tree`/`audio`), `glb_url`, `sha256`, `size_bytes`, `poly_count` | UVW 通用资产库 |
| `world_objects` | `instance_id`, `world_id`, `asset_id`, `pos_x/y/z`, `rot_x/y/z/w`, `scale_x/y/z`, `updated_by` | 房间内可编辑物体实例 |
| `world_audio` | `world_id`, `audio_url`, `is_playing`, `volume`, `updated_at` | 房间独立音乐持久化状态 |

---

## 5. 分阶段演进路线

| 阶段 | 对应客户端里程碑 | 后端交付目标 | 建议部署规模 |
| :--- | :--- | :--- | :--- |
| **Stage 1：本地/单机扩展** | **P0 – P2** | 扩展 `services/otherlife_sync/server.py`：加入 `world_id` 密码/白名单校验、`audio_state` 广播、`room_chat` 与 SQLite 持久化。 | 本机或单台测试机 |
| **Stage 2：公网 MVP（UVW 1.0 底座）** | **P3（PBR + 大型森林）** | 拆出 FastAPI（REST + WebSocket）+ PostgreSQL + 对象存储/CDN；上线 Token 鉴权与云端 `.glb` 房间/森林资产分发。 | 1 台 2 核 4G 云主机 + CDN（支撑数百并发） |
| **Stage 3：建造持久化与集群扩展** | **P4（复用 `Ctrl+B` + 地形）** | 上线 `world_objects` 持久化、`terrain_brush` 增量合并与 `.r32` 快照；高并发时引入 Redis Pub/Sub 水平扩容 WebSocket 网关。 | 多节点网关 + Redis + PG + CDN |
