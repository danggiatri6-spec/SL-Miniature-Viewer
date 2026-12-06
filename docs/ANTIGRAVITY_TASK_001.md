# Antigravity Task 001 — Inspect the Viewer and Produce an Implementation Map

## Mission

Prepare the first engineering investigation for SL Miniature Viewer. Do not implement miniature scaling yet. The purpose of this task is to inspect the actual Second Life Viewer source and identify verified extension points for parcel-scoped local rendering transforms.

Project requirements are defined in the repository README. Treat those requirements as authoritative.

## Upstream source

https://github.com/secondlife/viewer

Use the current upstream source revision as the baseline. Record the exact commit SHA and branch/tag. Do not assume class names, methods, or file paths from design notes or previous AI output.

## Required investigation

### 1. Build and repository baseline

- Inspect this repository and determine whether it contains a viewer fork yet.
- If it is only a specification repository, do not import or copy the entire upstream source automatically.
- Inspect the official viewer's current build instructions and supported build environments.
- Report the smallest reproducible baseline build procedure for the developer's environment.
- Record the upstream revision and relevant license / third-party notices that need to be preserved.

### 2. Parcel identity and boundary lifecycle

Find the actual source path for:

- current region and parcel identity;
- avatar agent position and parcel lookup;
- parcel crossing detection / updates;
- teleport and region transition;
- parcel data becoming unavailable or stale.

For each path, report exact file names, class names, method names, and relevant call relationships. Explain how a feature can reliably detect entry and exit without relying on stale cached parcel state.

### 3. Avatar rendering path

Trace the actual render path for:

- avatar root transform;
- skeleton and joint transforms;
- skinned / rigged mesh;
- mesh head and body;
- hair, clothing, and other attachments;
- attachments mounted to different joints;
- HUD attachments.

Identify whether each component inherits the avatar transform, uses a separate transform, or has a special rendering path. Do not assume that scaling the avatar root scales every component correctly.

### 4. Animation compatibility

Trace how animation updates affect:

- skeleton joints and joint matrices;
- AO-driven stand, walk, run, dance, and sit;
- Bento hands and facial animation;
- eye tracking;
- attachment transforms.

Identify the safest possible render-only insertion point. Explicitly identify risks such as animation overwriting transforms, double scaling, incorrect joint-space offsets, or attachment drift.

### 5. World object rendering path

Trace rendering for:

- regular prims;
- linked objects and child prims;
- mesh objects;
- object attachment cases;
- object center / pivot and render matrix generation.

Determine where a local-only object scale and a separate local-only layout transform could be applied without modifying the simulator object state or sending edit messages.

### 6. Dual-coordinate interaction risks

Trace the code paths for:

- camera position and camera target;
- mouse picking / ray intersection;
- object selection and edit handles;
- avatar movement destination;
- sit target and sitting;
- touch / interact actions.

For each, state whether it uses simulator coordinates, render coordinates, or both. Identify what would break if an object is visually relocated but its authoritative simulator position remains unchanged.

Do not implement coordinate remapping in this task.

## Required output

Create the following report in the repository:

docs/SOURCE_INVESTIGATION.md

The report must contain:

1. Exact upstream commit SHA and build baseline.
2. A table of verified source files and symbols for parcel lifecycle.
3. A table of verified source files and symbols for avatar, skeleton, rigged mesh, attachments, and HUD.
4. A table of verified source files and symbols for animation.
5. A table of verified source files and symbols for object rendering and transforms.
6. A table of verified source files and symbols for camera, picking, movement, sitting, and interaction.
7. A proposed minimal P1 parcel-scope prototype design.
8. A proposed minimal P2 avatar render-scale experiment.
9. A test matrix covering parcel entry, exit, boundary crossing, teleport, region change, disconnect, missing parcel data, third-party mesh head/body/clothing/hair, attachments, HUD, AO, Bento, and sit.
10. A list of unresolved risks and questions.

Every claimed source location must be verified in the checked-out source. Include line numbers where practical. If a path or symbol cannot be verified, mark it as unknown instead of guessing.

## Constraints

- Do not make broad code changes.
- Do not modify animation assets or keyframes.
- Do not send simulator object edits or avatar edits.
- Do not scale terrain, land, parcel boundaries, or region coordinates.
- Do not implement object rearrangement yet.
- Do not claim that miniature interaction works.
- Do not claim that Land Impact is reduced by local rendering changes.
- Do not create placeholder source files with invented class names.
- Do not commit upstream source code into this repository unless explicitly asked.

## Completion criteria

This task is complete only when the report is based on actual source inspection and the developer can use it to approve or reject specific insertion points before implementation begins.

At the end, provide a concise summary of verified facts, unknowns, and the recommended next smallest coding experiment.
