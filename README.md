# Interview-proto

Single source of truth for gRPC/Protobuf contracts ([ADR-0005](../docs/01-docs/4-adr/ADR-0005-grpc-traefik.md)), seed skills taxonomy (`taxonomy/skills.yaml`), and shared Docker Compose + Traefik config (`deploy/`).

## Layout
- `proto/`: contracts (`common`, `identity`, `interview`, `ai`, `cv`); `buf.yaml` (`STANDARD` minus `PACKAGE_VERSION_SUFFIX`, breaking `FILE`); `buf.gen.yaml` (local verification into gitignored `gen/`).
- `taxonomy/`: `skills.yaml` and deterministic generator (`generate_skills.py`).
- `deploy/`: `compose.yaml`, `.env.example`, Traefik v3 (`traefik/`), ParadeDB SQL (`postgres/`), ops scripts (`scripts/`).
- `Makefile`: `lint`, `format`, `format-check`, `breaking`, `generate`, `compose-check`, `check`, `server-{up,down,status}`.

## Services & Exposure
Internal h2c gRPC (canonical ports: [ADR-0002](../docs/01-docs/4-adr/ADR-0002-four-microservices.md)); Traefik v3 exposes gRPC-Web for public routes only:

| Service | Proto Services | Internal Target | Traefik gRPC-Web Route |
|---|---|---|---|
| Identity | `identity.IdentityService` | `identity:8101` | `/identity.IdentityService/` |
| Interview | `interview.InterviewService` | `interview:8102` | `/interview.InterviewService/` |
| AI | `ai.AdminService` | `ai:8103` | `/ai.AdminService/` |
| AI (internal) | `ai.SessionService`, `ai.KnowledgeService` | `ai:8103` | Not routed |
| CV | `cv.CvService` | `cv:8104` | `/cv.CvService/` |

## Consumer Code Generation
```bash
buf generate https://github.com/NgMinPhuc/Interview-proto.git#tag=v0.1.0  # or #branch=dev
```
- **Go (`Interview-service`)**: `managed.enabled: true`, `go_package_prefix: github.com/NgMinPhuc/Interview-service/gen/proto`, plugins `protocolbuffers/go:v1.36.12`, `grpc/go:v1.5.1` (`out: gen/proto`, `opt: [paths=source_relative]`).
- **Java (`Identity-service`)**: `protocolbuffers/java:v36.2`, `grpc/java:v1.71.0` (`out: build/generated/proto`).
- **Python (`AI-service`, `CV-service`)**: `protocolbuffers/python:v35.1`, `protocolbuffers/pyi:v35.1`, `grpc/python:v1.71.0` (`out: src/gen`).
- **TypeScript (`Interview-client`)**: `bufbuild/es:v2.17.0` (`out: src/gen`, `opt: [target=ts]`).

## Commands & Deploy (`ap-southeast-2`)
```bash
make check                                                     # format-check, lint, generate, compose-check
docker compose -f deploy/compose.yaml --profile infra up -d    # local infra-only dev
```
For EC2 (`ap-southeast-2`) full-stack deployment, secrets, GHCR login, memory budget, and on-demand start/stop, see [deploy/DEPLOY_CHECKLIST.md](deploy/DEPLOY_CHECKLIST.md).
