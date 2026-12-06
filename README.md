# SL Miniature Viewer

A Second Life Viewer research project for creating a locally rendered miniature environment on a parcel, while keeping the simulator's authoritative world state unchanged.

> **Status: design / research stage.** This repository is currently a project specification, not a working viewer fork. No claim is made that avatar scaling, rigged-mesh compatibility, miniature-world interaction, or land-impact reduction has been implemented.

## Product goal

Build an optional miniature mode for a parcel selected by the user:

- Keep land, terrain, parcel boundaries, region coordinates, and simulator state at their normal scale.
- Apply local rendering transforms to eligible avatars and objects inside the selected parcel.
- Reorganize the local visual arrangement to use parcel space more effectively (layout mode B).
- Restore normal rendering immediately when the viewer leaves the authorized parcel or loses reliable parcel context.
- Keep the experience local to this viewer. Do not silently move or resize simulator objects.

The feature must be opt-in, reversible, previewable, and safe by default.

## Non-negotiable invariants

1. **Land is never scaled.** Terrain, parcel boundaries, region origin, and the simulator coordinate system always use identity transforms.
2. **No server-side mutation for visual mode.** Local miniature transforms must never be sent as object edits, avatar edits, or movement updates.
3. **Parcel isolation.** Objects outside the selected parcel are not transformed. Cross-parcel or ambiguously owned objects are excluded by default.
4. **Fail open to normal view.** On parcel uncertainty, teleport, region change, disconnect, missing object data, or internal error, clear miniature transforms and render at 100%.
5. **HUD stays screen-sized.** HUD attachments are excluded from avatar/world scaling.
6. **Animation data is not rewritten.** Do not modify animation assets, keyframes, AO timing, movement cycles, Bento facial animation, or eye tracking to achieve visual scale.
7. **Visual scale is not Land Impact optimization.** Client-side scaling does not reduce server LI or create simulator capacity.

## Scope

### In scope

- Parcel-scoped miniature mode.
- Local-only avatar and object render transforms.
- Avatar coverage research: body, skeleton, mesh head, mesh body, rigged clothing, hair, eyes, lashes, brows, teeth, tongue, jewelry, and attachments.
- HUD exclusion.
- Building / room / furniture hierarchy analysis.
- Local miniature layout preview, manual grouping, pinning, exclusion, and reset.
- Coordinate mapping research for camera, picking, navigation, sitting, and object interaction.
- A separate, evidence-based Land Impact inspection and optimization advisory module.

### Out of scope for the first prototype

- Changing simulator-side object sizes or positions automatically.
- Bypassing parcel permissions, region limits, or Land Impact accounting.
- Promising full interaction compatibility before coordinate mapping has been demonstrated.
- Requiring creators to provide source meshes or special miniature-ready content.
- Replacing third-party mesh bodies, heads, clothing, or attachments.

## Two distinct transforms

Keep these concepts separate in code and persisted settings:

- **ObjectScale** — scales an object's rendered geometry around a defined pivot.
- **LayoutTransform** — changes the object's local visual position and orientation in the miniature presentation.
- **AvatarScale** — avatar-specific render transform, validated against skeleton, rigged mesh, attachments, and animation.
- **LandTransform** — always identity; land is not part of the miniature transform graph.

For a point P scaled around pivot C by factor s:

    P_scaled = C + s * (P - C)

A layout transform is applied separately; do not multiply the region's authoritative coordinates by the miniature scale.

## Layout mode B: shrink and rearrange

The preferred presentation is not merely to shrink objects in place. The local layout engine should:

1. Discover candidate objects and their parent/link relationships.
2. Infer building, room, and furniture groups conservatively.
3. Treat a building as a hierarchy: exterior, walls, doors, windows, floors, stairs, rooms, and interior furnishings.
4. Scale a building group consistently, preserving internal spatial relationships.
5. Reposition building groups in the parcel's miniature presentation.
6. Optionally optimize furniture within its inferred room, without changing room membership.
7. Show a preview and allow manual group, lock, exclude, and reset operations.

Inference is not guaranteed for arbitrary third-party content. When hierarchy is uncertain, keep the group in place or ask for manual grouping rather than guessing.

## Avatar requirements

The intended result is a coherent miniature avatar, not just a smaller root prim. The investigation must cover:

- Avatar root and skeleton transforms.
- Skinned / rigged mesh and non-rigged attachments.
- Mesh head and body, clothing, hair, eyes, lashes, brows, teeth, tongue, jewelry, and body attachments.
- Attachments mounted at different skeleton joints.
- HUD attachments excluded from scaling.
- Stand, walk, run, dance, sit, and other AO-driven animations.
- Bento fingers, facial expressions, and eye tracking.

The implementation must be located in the final render-transform path where possible. It must not rewrite animation keyframes or simulator movement. Each attachment/render path must be inspected; applying one root matrix and assuming universal compatibility is not acceptable.

## The dual-world problem

The simulator owns authoritative positions, collision, movement, and object state. The miniature presentation has local visual positions. These are not interchangeable.

A future interaction adapter may need to map between:

- simulator/world coordinates;
- miniature presentation coordinates;
- camera and picking rays;
- avatar navigation targets;
- sit targets and interaction points;
- object selection and edit handles.

Until this mapping is implemented and tested, the prototype must label miniature rearrangement as **visual presentation only**. It must not imply that a user can physically walk into a locally relocated room or sit on locally relocated furniture when the simulator still evaluates the original coordinates.

## Parcel safety

- Identify parcel context from authoritative viewer parcel data, not from a stale cached position alone.
- Track parcel identity and region identity.
- Re-evaluate on movement, parcel crossing, teleport, region transition, and parcel-data updates.
- Apply transforms only to objects whose parcel membership can be established safely.
- Clear transforms on exit, uncertainty, disconnect, or failure.
- Add boundary hysteresis only to prevent flicker; it must not delay restoration after a confirmed exit.
- Never affect neighboring parcels or public land by default.

## Land Impact advisory (separate feature)

The viewer may inspect available object/mesh information and provide optimization suggestions, such as LOD review, physics-shape simplification, duplicate-geometry review, and replacement candidates.

Important distinctions:

- Local rendering scale does not change server Land Impact.
- Mesh download/streaming, physics, and server weights can behave differently.
- A suggested optimization is not a confirmed LI reduction.
- Only simulator-recalculated values after a permitted upload or object replacement can confirm the result.
- Region object bonus / parcel capacity is governed by simulator and estate permissions, not by a viewer-side bypass.

## Development plan

### P0 — Repository and viewer baseline
- Confirm upstream viewer revision, build instructions, supported platforms, and license obligations.
- Establish a reproducible build before changing rendering code.
- Record baseline login, parcel crossing, avatar rendering, and attachment behavior.

### P1 — Parcel scope prototype
- Detect parcel/region transitions.
- Add a diagnostic overlay showing current parcel identity and whether miniature mode is eligible.
- Prove that transforms are always cleared on exit and on uncertain state.

### P2 — Avatar render-transform spike
- Prototype one configurable avatar scale in the final render path.
- Test third-party mesh head/body/clothing/hair/attachments.
- Test AO, walk/run/dance/sit, Bento hands, face, and eye tracking.
- Do not proceed to broad implementation until the compatibility matrix is documented.

### P3 — Object rendering scale
- Scale eligible objects locally without server edits.
- Validate pivots, linked objects, child prims, mesh objects, and attachments.

### P4 — Local hierarchy and layout preview
- Infer building/room/furniture groups.
- Add manual grouping, locking, exclusion, preview, and reset.
- Keep the first version visual-only.

### P5 — Coordinate mapping and interaction
- Investigate camera, picking, navigation, sitting, and interaction adapters.
- Enable interactive miniature mode only for workflows that pass end-to-end tests.

### P6 — Land Impact advisory
- Report measurable source values and confidence.
- Separate estimates from simulator-confirmed LI results.

## Engineering rules for contributors and coding agents

1. Inspect the current upstream source before naming classes, methods, or insertion points. Do not invent APIs.
2. Prefer a small, testable technical spike over a large speculative implementation.
3. Keep server state and local presentation state separate in types and APIs.
4. Every transform must have an owner, scope, lifecycle, and guaranteed reset path.
5. Add tests for parcel entry, parcel exit, teleport, region crossing, missing data, and exceptions.
6. Do not claim support for an avatar component until it has been tested in-world.
7. Document unsupported cases and fail safely.
8. Keep the upstream merge/rebase path manageable; isolate the feature behind a setting or feature flag.

## First engineering deliverable

Before implementing miniature scaling, produce a source investigation report for the selected upstream Second Life Viewer revision:

- repository revision and build status;
- parcel identity / crossing event path;
- avatar root, skeleton, rigged mesh, attachment, and HUD render paths;
- object and linked-object render paths;
- camera, picking, navigation, and sit-target paths;
- proposed insertion points with exact source file and symbol references;
- a minimal P1/P2 prototype plan and test matrix.

Do not start a broad refactor until this report is reviewed.

## Upstream

The project is intended to be based on the open-source Second Life Viewer:

https://github.com/secondlife/viewer
