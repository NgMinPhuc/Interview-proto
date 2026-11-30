# Interview-proto

Single source of truth for the platform's gRPC/Protobuf contracts (ADR-0005), seed skills taxonomy (`taxonomy/skills.yaml`), and shared Docker Compose + Traefik deployment config (`deploy/`).

## Repository Layout

| Path | Purpose |
|---|---|
| `proto/` | Protobuf/gRPC contracts (`common`, `identity`, `interview`, `ai`, `cv`) |
| `taxonomy/` | Seed skills taxonomy (`skills.yaml`) and deterministic generator (`generate_skills.py`) |
| `deploy/` | Shared Docker Compose (`compose.yaml`), Traefik v3 routing (`traefik/`), ParadeDB init SQL (`postgres/`) |
| `buf.yaml` | Buf v2 module, lint (`STANDARD` minus `PACKAGE_VERSION_SUFFIX`), and breaking (`FILE`) rules |
| `buf.gen.yaml` | Remote plugin config generating Go, Java, Python, and TypeScript stubs into `gen/` (gitignored) |
| `Makefile` | Local workflow targets (`lint`, `format`, `format-check`, `breaking`, `generate`, `compose-check`, `check`) |

## Services & Exposure

Four microservices communicate over internal h2c gRPC; Traefik v3 translates browser gRPC-Web to h2c for public routes only:

| Service | Proto Services | Internal Target | Traefik gRPC-Web Route |
|---|---|---|---|
| Identity | `identity.IdentityService` | `identity:8101` | `/identity.IdentityService/` |
| Interview | `interview.InterviewService` | `interview:8102` | `/interview.InterviewService/` |
| AI | `ai.AdminService` | `ai:8103` | `/ai.AdminService/` (only exposed AI service) |
| AI (internal) | `ai.SessionService`, `ai.KnowledgeService` | `ai:8103` | Not routed (internal-only) |
| CV | `cv.CvService` | `cv:8104` | `/cv.CvService/` |

## Consumer Code Generation

Consumers (`Identity-service` Java, `Interview-service` Go, `AI-service` Python, `CV-service` Python, `Interview-client` TypeScript) generate stubs with their own `buf.gen.yaml` directly from a git branch or tag:

```bash
# Pin to a release tag (recommended) or track dev
buf generate https://github.com/NgMinPhuc/Interview-proto.git#tag=v0.1.0
buf generate https://github.com/NgMinPhuc/Interview-proto.git#branch=dev
```

To generate all four language targets locally into `gen/` (gitignored) for verification:

```bash
make generate
```

## Quick Commands

```bash
make lint                                        # Run buf lint
make format                                      # Format .proto files in place
make generate                                    # Generate Go/Java/Python/TS stubs into gen/
make check                                       # Run format-check, lint, generate, compose-check
docker compose -f deploy/compose.yaml config -q  # Validate Compose config directly
```
