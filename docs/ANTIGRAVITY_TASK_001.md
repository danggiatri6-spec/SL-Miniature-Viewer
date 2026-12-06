# Otherlife Hybrid World Viewer — Antigravity Development Task 001

> Project direction: **SL Hybrid World Viewer / Otherlife**
>
> This task supersedes the former miniature-world investigation. The miniature concept is discontinued.

## 0. Mission and non-negotiable direction

Build a custom Second Life-compatible viewer experience in which the original Second Life avatar and social session remain available while the visible environment and selected movement/gameplay systems are provided by an Otherlife world layer.

The product concept:

**Bring Your Second Life. Enter Another Life.**

Second Life is initially used as an identity, avatar, appearance, and social-session source. Otherlife provides a separately authored world, scene rendering, movement, physics, multiplayer world state, and gameplay.

This repository is currently an engineering project/specification unless inspection proves otherwise. Do not assume a working viewer fork exists.

### Absolutely discontinued: miniature mode

Do not implement, preserve as an active feature, or propose:
- avatar/body/mesh/clothing/hair/attachment scaling;
- prim, object, building, or vehicle scaling;
- parcel/region/terrain shrinking or resizing;
- miniature coordinate mapping;
- miniature object rearrangement or layout transforms;
- parcel-triggered miniature mode.

Do not spend investigation time on the former parcel-scaling design. Historical code or documents may remain in Git history, but the active architecture and new documentation must not depend on them.

## 1. Product architecture

### 1.1 Second Life responsibilities

Subject to verification against current upstream source, keep the existing SL client/session responsible for:
- authentication and connection lifecycle;
- simulator/region session and required heartbeat/network traffic;
- friends, IM, groups, and other native social features;
- avatar appearance and outfit loading;
- skeleton, joints, Bento, facial/eye behavior;
- mesh head/body, rigged mesh clothing, hair, shoes, and attachments;
- native animation/AO behavior to the extent supported by the simulator and viewer;
- inventory and asset retrieval under the applicable permissions and platform rules.

Do not assume every item above can be cleanly separated from the simulator. Trace actual source and document dependencies.

### 1.2 Otherlife responsibilities

Otherlife should own:
- independently authored world scenes (glTF/GLB or another justified format);
- terrain, water, sky, lighting, PBR materials, buildings, props, and world streaming;
- a local player controller for Otherlife movement;
- collision, gravity, jumping, stairs, and later vehicles;
- multiplayer Otherlife position and motion synchronization;
- world instances/regions, activities, quests, and gameplay;
- eventually its own accounts, avatar/asset pipeline, creator tools, progression, and economy.

The first milestone is not a full MMO. It is a technically proven hybrid scene with one complete SL avatar and a small Otherlife environment.

### 1.3 Separation principle

Keep simulator-authoritative state and Otherlife presentation/game state separate.

A proposed conceptual model (not an assertion about existing source symbols):

```cpp
struct HybridAvatarState
{
    UUID avatar_id;

    // Authoritative state received from the SL simulator.
    Transform sl_transform;

    // Presentation/gameplay state in the Otherlife world.
    Transform otherlife_transform;

    bool use_otherlife_transform;
};
```

Do not directly overwrite SL authoritative position fields with Otherlife coordinates. Prefer a clearly isolated render/presentation transform layer. The exact insertion point must be discovered from source before coding.

All avatar visual parts must remain coherent: body, skeleton, rigged mesh, head, clothing, hair, shoes, attachments, and held objects. HUD behavior must remain screen-space/native where appropriate.

## 2. Task 001 — source investigation before implementation

### 2.1 Upstream baseline and repository status

Inspect:
- this repository and its current branch/history;
- official upstream viewer: https://github.com/secondlife/viewer
- current official build instructions and supported environments;
- relevant viewer license and third-party notices.

Record:
- exact upstream commit SHA, branch/tag, and inspection date;
- whether this repository contains a viewer fork or only project documentation;
- developer OS/toolchain requirements;
- a minimal reproducible build path;
- required notices and redistribution constraints.

Do not import the entire upstream viewer into this repository automatically.

### 2.2 Existing SL session and network lifecycle

Trace the actual source for:
- login and logout;
- region connection and region transition;
- agent update / movement messages;
- heartbeat and network servicing;
- teleport and disconnect/reconnect;
- avatar updates and object updates.

Answer:
- Which loops and messages must continue for a valid SL session?
- Can local movement input be intercepted without stopping required SL network servicing?
- What happens if the Otherlife controller moves the visible avatar while SL continues to report an anchor position?
- What simulator-side behavior, camera behavior, or server correction may occur?
- What are the limits of avatar visibility and updates for other users? Verify rather than assuming all avatars in one region remain fully visible at arbitrary distances.

Do not disable the native network loop.

### 2.3 Avatar rendering and transform graph

Trace the real source path for:
- avatar root transform;
- skeleton and joint matrices;
- skinned/rigged mesh rendering;
- mesh head and body;
- clothing, hair, shoes, and attachments;
- attachments mounted on different joints;
- held objects;
- HUD attachments.

For every category, identify:
- source files and exact symbols;
- how its world transform is computed;
- whether it inherits avatar/root/joint transforms;
- whether it uses a separate object-render path;
- whether the proposed presentation transform can affect it consistently.

Do not assume all attachments are rendered through one avatar draw pool. In particular, verify how rigged mesh attachments and ordinary attached objects are submitted and transformed.

### 2.4 Animation compatibility

Trace:
- simulator animation state updates;
- local animation playback and priority;
- AO behavior;
- stand, walk, run, jump, sit, dance;
- Bento hand/finger and facial animation;
- eye tracking;
- joint update order;
- attachment position updates derived from joints.

Clarify which animation state is authoritative, local-only, or simulator-visible. Do not assume a locally selected AO animation UUID is automatically replicated to other viewers.

For the first prototype, prefer a small high-level motion state (idle/walk/run/jump/sit) that can be mapped to available legal/native animations. Do not modify animation assets or keyframes.

### 2.5 Scene replacement and rendering composition

Investigate the least invasive way to:
- keep the SL avatar visible;
- hide or bypass the normal SL environment for a local viewer mode;
- render a local Otherlife scene;
- maintain correct depth, lighting, transparency, and camera composition;
- switch back to the normal SL view without corrupting native state.

Explicitly distinguish:
- terrain and water;
- sky/environment rendering;
- ordinary prims and mesh objects;
- avatar attachments and rigged mesh;
- HUD and screen-space UI;
- particles, effects, and other special render paths.

Do not use a broad “hide all objects” switch until it is proven that it will not hide avatar attachments, clothing, hair, held objects, or HUD elements.

Identify whether the first prototype should use an embedded scene renderer, an existing viewer rendering abstraction, or a separate render pass. Recommend the smallest viable approach based on verified source.

### 2.6 Dual-coordinate camera and interaction boundary

Trace actual code for:
- camera position, target, and follow behavior;
- mouse picking and ray intersection;
- object selection;
- avatar movement destinations;
- sitting and sit targets;
- touch/interact actions;
- chat range and native social interactions;
- teleport and region transitions.

For each, label the coordinate space:
- SL simulator coordinates;
- Otherlife world coordinates;
- screen/camera coordinates;
- mixed/derived.

The first prototype may limit interactions deliberately. Define a clear boundary:
- Otherlife movement and collision use Otherlife coordinates;
- SL login/session/social functions continue to use native SL state;
- native SL object editing, touching, sitting, teleporting, and interaction must not silently act on visually relocated objects as though their SL positions had changed.

If a feature cannot be made coherent in the first milestone, disable it explicitly in hybrid mode and explain the limitation. Never silently send incorrect simulator actions.

### 2.7 Multiplayer architecture investigation

Evaluate a small independent Otherlife session service. For the prototype, consider WebSocket before custom UDP.

Propose a minimal message model containing fields equivalent to:
- world_id;
- session_id;
- avatar_id;
- sequence number;
- timestamp;
- Otherlife position and rotation;
- high-level motion state;
- grounded/sitting state where relevant.

Investigate:
- authentication/session binding;
- server-side validation of movement and world membership;
- reconnect and stale-message handling;
- interpolation/smoothing;
- authoritative ownership of rewards, inventory, progression, and economy.

Clients must not be trusted to self-award currency, items, quest completion, or other valuable outcomes. Do not implement an economy in Task 001.

### 2.8 Physics decision

Do not introduce Jolt or another full physics engine before proving avatar rendering and movement separation.

Recommend a staged approach:
1. simple local character controller and static collision for the first movement experiment;
2. evaluate Jolt or another physics engine only after the scene and avatar transform boundary is stable;
3. vehicles and complex dynamic physics are later milestones.

Explain the trade-offs and integration cost.

## 3. Required report

Create:

`docs/SOURCE_INVESTIGATION.md`

The report must include:

1. repository status and exact upstream revision;
2. build baseline and environment requirements;
3. SL login/session/network lifecycle findings;
4. verified avatar/skeleton/rigged-mesh/attachment/HUD source map;
5. verified animation/AO/Bento source map;
6. verified scene/environment/object rendering source map;
7. camera/picking/movement/sit/interaction coordinate-space map;
8. proposed scene replacement/render composition strategy;
9. proposed dual-coordinate avatar presentation design;
10. multiplayer WebSocket prototype design and trust boundaries;
11. staged physics recommendation;
12. test matrix;
13. unresolved technical, licensing, policy, and product risks;
14. the single smallest recommended coding experiment.

Every source claim must be checked against the actual upstream checkout. Include file paths, exact symbol names, call relationships, and line numbers where practical. If not verified, label it UNKNOWN. Never invent a class, method, file path, or API.

## 4. Test matrix

At minimum, define expected behavior and evidence for:

| Area | Cases |
|---|---|
| Viewer/session | login, logout, disconnect, reconnect, teleport, region crossing |
| Native network | agent updates, heartbeat, avatar updates continue during hybrid mode |
| Avatar | default avatar, mesh body, mesh head, Bento, deformers |
| Attachments | hair, clothing, shoes, held objects, multiple joint attachment points |
| HUD | HUD visibility, click interaction, screen-space positioning |
| Animation | idle, walk, run, jump, sit, dance, AO, Bento hands, facial/eye behavior |
| Scene | Otherlife scene visible; normal SL terrain/environment hidden only in intended mode |
| Rendering | transparency, alpha, depth, shadows/lighting, camera clipping |
| Coordinates | SL authoritative transform remains separate from Otherlife transform |
| Camera | follow camera, orbit, first-person if supported, collision |
| Interaction | picking, touch, edit, sit, teleport behavior clearly defined |
| Multiplayer | two clients, movement updates, interpolation, disconnect, reconnect, stale sequence |
| Recovery | disable hybrid mode and return to normal SL view without persistent state corruption |

Use screenshots, logs, and reproducible steps as evidence. A successful compile alone is not proof of correct behavior.

## 5. Milestone plan (do not skip ahead)

### M0 — source investigation (this task)

Deliver the report only. No broad code changes.

### M1 — single-user scene composition proof

Goal: render one complete native SL avatar in a small local Otherlife test scene.

Requirements:
- preserve avatar appearance and all supported attachments;
- render a simple local scene (one room or outdoor test area);
- do not change SL authoritative avatar coordinates;
- provide a clear toggle back to normal SL rendering;
- no multiplayer, economy, quests, or full physics engine yet.

Acceptance:
- body, mesh head, clothing, hair, shoes, attachments, and HUD are not accidentally lost;
- animation remains coherent;
- toggle off restores normal SL view;
- no simulator edit messages are sent by the experiment.

### M2 — avatar dual-transform proof

Goal: demonstrate that the visible avatar can move in Otherlife presentation space while SL authoritative state remains distinct.

Acceptance:
- every visual avatar component follows the same presentation transform;
- camera follows the visible avatar;
- SL session and required network servicing continue;
- server corrections do not create unexplained snapping or state corruption;
- known limitations are documented.

### M3 — local controller and collision

Goal: add local walk/run/jump and static collision in the Otherlife scene.

Acceptance:
- predictable movement, gravity, floor detection, and basic obstacle collision;
- native SL movement/network behavior remains stable;
- movement mode can be exited safely.

### M4 — two-client Otherlife synchronization

Goal: two logged-in test clients see each other in the Otherlife scene.

Acceptance:
- server-bound sessions and avatar IDs;
- validated, sequenced movement messages;
- interpolation and reconnect handling;
- no claim that SL's own region visibility guarantees arbitrary-distance Otherlife visibility.

### M5 — product prototype

Only after M1–M4 pass, investigate activities, creator workflows, independent accounts, and a gradual path toward an Otherlife-native avatar/asset ecosystem.

## 6. Legal, policy, and asset constraints

- Do not assume private distribution or a private server exempts the project from Linden Lab viewer policies, terms, or intellectual-property restrictions.
- Before distributing a modified viewer, verify the current official Third Party Viewer Policy, applicable terms, open-source license obligations, trademark rules, and required notices.
- Do not extract, copy, store, redistribute, or forward SL mesh, textures, sounds, animations, or other assets unless the relevant permissions and applicable rules allow it.
- Do not represent SL inventory, identity, social data, or assets as automatically transferable to an independent Otherlife client.
- A future independent Otherlife client needs its own avatar/asset pipeline or explicit creator licensing/permission.
- Record questions requiring legal review; do not make legal conclusions from assumptions.

## 7. Engineering rules for Antigravity

1. Inspect actual source before proposing implementation symbols.
2. Do not invent APIs, files, classes, or methods.
3. Do not perform broad refactors during investigation.
4. Do not change SL authoritative position/state to fake Otherlife movement.
5. Do not break the native network/session loop.
6. Do not hide avatar attachments by using an unverified global object-render toggle.
7. Do not claim AO or animation replication without testing it with a second viewer.
8. Do not add Jolt, custom UDP, economy, or a full MMO server in M0/M1.
9. Keep experiments behind a feature flag and make normal SL mode recoverable.
10. Report blockers honestly. A documented “not feasible through this insertion point” is better than a fragile workaround.

## 8. Completion response

When M0 is complete, report:
- verified facts;
- unknowns and blockers;
- exact source files/symbols found;
- recommended render insertion point and why;
- the smallest M1 experiment;
- build/test evidence;
- policy/licensing questions still requiring review.

**Do not begin M1 until the source investigation report is reviewed and the proposed insertion points are approved.**
