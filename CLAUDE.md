# CLAUDE.md — Interview-proto

## Purpose & Scope
Single source of truth for gRPC/Protobuf contracts (`proto/`), seed skills taxonomy (`taxonomy/skills.yaml`), and shared Docker Compose + Traefik config (`deploy/`). Contains **no** service business logic or generated artifacts.

## Key Rules
- **No package version suffix**: Packages are `common`, `identity`, `interview`, `ai`, `cv` so Traefik routes `<pkg>.<Service>/*` directly (e.g., `/ai.AdminService/`).
- **Exposure boundary**: Only `ai.AdminService` is routed via Traefik for the AI service; `ai.SessionService` and `ai.KnowledgeService` remain strictly internal.
- **Errors**: Use standard `google.rpc.Status` (no custom error envelope wrappers).
- **Buf lint & breaking**: `buf.yaml` uses `STANDARD` lint minus `PACKAGE_VERSION_SUFFIX`, and `FILE` breaking checks. CI runs `buf breaking` against `main` (the released contract).
- **Generated code**: `gen/` is gitignored; consumers run `buf generate` from git tags/branches.
- **Branch workflow**: GitHub branch protection/rulesets cannot be enabled on a private repo under GitHub Free (HTTP 403), so `feat/*` → PR → `dev` → `main` is enforced by convention.

## Verification
```bash
make check                                       # format-check, lint, generate, compose-check
make breaking                                    # buf breaking against .git#branch=main
docker compose -f deploy/compose.yaml --profile infra config -q  # validate infra profile
docker compose -f deploy/compose.yaml --profile full config -q   # validate full stack
```
