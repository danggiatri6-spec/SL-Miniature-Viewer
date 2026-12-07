# Backend migration notice

**Canonical backend home:** https://github.com/danggiatri6-spec/inrealm

Backend and product-service requirements previously mixed into this Viewer planning repository have been migrated to InRealm. From this point forward, implement and maintain the following only in InRealm:

- platform identity, account lifecycle and authorized SL identity linking;
- world catalog, world/instance/region model, ownership and lifecycle;
- Resident / Commercial capabilities, quotas, templates and entitlements;
- membership, roles, grants, invitations and access policies;
- sessions, presence, authoritative world state and realtime replication;
- social, activities, creator workflows, native assets, moderation and economy;
- backend persistence, APIs, migrations, CI and operations.

Viewer-specific work remains here or in the SL Viewer source repository: rendering, Avatar presentation, SL session compatibility, input routing, HUD, camera, local presentation transforms and client integration.

## Migrated source documents

| Source in this repository | InRealm canonical destination |
|---|---|
| `docs/CORE_DEVELOPMENT_BLUEPRINT.md` | `inrealm/docs/PRODUCT_BACKEND_REQUIREMENTS.md` |
| `docs/OTHERLIFE_UVW_STRATEGIC_POSITIONING.md` | `inrealm/docs/PRODUCT_BACKEND_REQUIREMENTS.md` |
| Backend/service sections of `docs/ARCHITECTURE.md` | `inrealm/docs/ARCHITECTURE.md` and `PRODUCT_BACKEND_REQUIREMENTS.md` |

The original documents are retained as historical planning records and may still describe the client integration context. They are no longer the canonical place to add backend requirements or backend implementation.

**Boundary rule:** Viewer calls versioned InRealm APIs/protocols; it does not own product accounts, world permissions, durable world state, economy or backend policy. UVW remains a reusable technology layer and does not absorb InRealm-specific business rules.
