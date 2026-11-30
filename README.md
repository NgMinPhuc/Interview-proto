# Interview-proto

Single source of truth for the platform's gRPC/Protobuf contracts (ADR-0005), seed skills taxonomy (`taxonomy/skills.yaml`), and shared Docker Compose + Traefik deployment config (`deploy/`).

## Repository Layout

| Path | Purpose |
|---|---|
| `proto/` | Protobuf/gRPC contracts (`common`, `identity`, `interview`, `ai`, `cv`) |
| `taxonomy/` | Seed skills taxonomy (`skills.yaml`) and deterministic generator (`generate_skills.py`) |
| `deploy/` | Shared Docker Compose (`compose.yaml`), `.env.example`, Traefik v3 (`traefik/`), ParadeDB SQL (`postgres/`) |
| `buf.yaml` | Buf v2 module, lint (`STANDARD` minus `PACKAGE_VERSION_SUFFIX`), and breaking (`FILE`) rules |
| `buf.gen.yaml` | Repo-local verification config generating Go, Java, Python, and TypeScript stubs into `gen/` (gitignored) |
| `Makefile` | Local targets (`lint`, `format`, `format-check`, `breaking`, `generate`, `compose-check`, `check`) |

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

Each consumer maintains its own `buf.gen.yaml` and generates stubs from a release tag (recommended) or `dev`:

```bash
buf generate https://github.com/NgMinPhuc/Interview-proto.git#tag=v0.1.0  # or #branch=dev
```

**Go (`Interview-service`)** — enable managed mode with `go_package_prefix` set to the consumer's Go module so `go build` resolves `common` imports without `Interview-proto` publishing a Go module:

```yaml
version: v2
managed:
  enabled: true
  override:
    - file_option: go_package_prefix
      value: github.com/NgMinPhuc/Interview-service/gen/proto
plugins:
  - remote: buf.build/protocolbuffers/go:v1.36.12
    out: gen/proto
    opt: [paths=source_relative]
  - remote: buf.build/grpc/go:v1.5.1
    out: gen/proto
    opt: [paths=source_relative]
```

**Other consumers** (`version: v2`, `managed.enabled: false`; see `buf.gen.yaml` for exact pins):

| Consumer | Remote Plugins | Output / Opts |
|---|---|---|
| `Identity-service` (Java) | `protocolbuffers/java:v36.2`, `grpc/java:v1.71.0` | `out: build/generated/proto` |
| `AI-service`, `CV-service` (Python) | `protocolbuffers/python:v35.1`, `protocolbuffers/pyi:v35.1`, `grpc/python:v1.71.0` | `out: src/gen` |
| `Interview-client` (TS, protobuf-es) | `bufbuild/es:v2.17.0` | `out: src/gen`, `opt: [target=ts]` |

## Quick Commands

```bash
make check                                                     # format-check, lint, generate, compose-check
make lint && make format                                       # lint or format .proto files in place
make generate                                                  # verify all 4 targets locally into gen/
cp deploy/.env.example deploy/.env                             # configure local env (override secrets in prod)
docker compose -f deploy/compose.yaml --profile infra up -d    # local infra-only dev
```

## Deploy EC2

1. Create `deploy/secrets/jwt_private.pem` with `Identity-service/scripts/gen-jwt-key.sh`; it is git-ignored and mounted read-only into `identity`.
2. `cp deploy/.env.example deploy/.env`, replace every `[SECRET - MUST REPLACE IN PROD]`. Make BCrypt hashes with `Identity-service/scripts/hash-secret.sh` and keep them in single quotes.
3. Images on GHCR are private. Log in with a PAT scoped only to `read:packages`; never write the token to a file:
   ```bash
   echo "$GHCR_PAT" | docker login ghcr.io -u <github-user> --password-stdin
   ```
4. `docker compose -f deploy/compose.yaml --profile full up -d`. `identity` reports healthy within 120s (`start_period`).
