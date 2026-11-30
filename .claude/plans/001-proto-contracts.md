# Plan 001: Hoàn thiện Interview-proto (hợp đồng chung) + luồng nhánh main/dev/feature

- **Status**: Completed
- **Date**: 2026-11-30 | **Subagents**: gryffindor: plan-api-designer ×2, build-backend-dev ×2, build-devops, review-code, review-security, support-doc-writer
- **Target Components**: `{buf.yaml,buf.gen.yaml,proto/**,taxonomy/,deploy/,Makefile,README.md,CLAUDE.md,.github/}`

---

## 1. Objective & Scope
Repo proto là nguồn hợp đồng duy nhất (ADR-0005) theo đúng RPC trong `docs/<service>/README.md`, ADR-0002 (`SessionState` có `schema_version`, danh mục kỹ năng seed), sinh được Go/Java/Python/TS bằng `buf`, CI xanh. Ngoài phạm vi: sửa consumer (Identity/Interview/AI/Client đang có proto cũ `mydream`, `com.nmin.identity`), merge lên `main`.

---

## 2. Implementation Steps
- [x] **Step 1: Nhánh** - tạo `dev` từ `main` rồi push; tạo `feat/proto-contracts` từ `dev`; thử bật protection/ruleset cho `main`, `dev` (repo private gói Free có thể không cho → báo lại)
- [x] **Step 2: Thiết kế contract** (plan-api-designer ×2 song song, read-only) - A: `common`, `identity`, `interview`; B: `ai` (`SessionService`, `KnowledgeService`, `AdminService`, `SessionState`), `cv`. Package không hậu tố version để Traefik route `ai.AdminService/*` đúng docs; lỗi dùng `google.rpc.Status`; `request_id` cho `SubmitAnswer`
- [x] **Step 3: Viết proto** (build-backend-dev ×2 song song theo nhóm A/B) - `proto/<pkg>/*.proto`, có `go_package`/`java_package`; `SuggestImprovements` server-streaming, còn lại unary (`ConductTurn` unary có deadline)
- [x] **Step 4: buf + sinh code** (build-devops) - `buf.yaml` v2 (lint STANDARD, breaking FILE), `buf.gen.yaml` remote plugin Go/grpc-go, Java/grpc-java, Python/grpc+pyi, TS (protobuf-es); `gen/` gitignore; `Makefile`: `lint`, `format`, `breaking`, `generate`, `check`
- [x] **Step 5: Danh mục kỹ năng seed** (build-backend-dev) - `taxonomy/skills.yaml` (208 kỹ năng B + alias) sinh bằng script từ `docs/data/taxonomy/` (b_ranking + synonym SO), ghi nguồn/license
- [x] **Step 6: Deploy chung** (build-devops) - `deploy/compose.yaml` (Traefik `grpcWeb`+CORS, 4 service, ParadeDB 4 database, Jaeger) + `deploy/traefik/` route theo tên service proto (AI chỉ `ai.AdminService`); image service để placeholder tới khi repo có Dockerfile
- [x] **Step 7: CI** (build-devops) - giữ `ci.yml` hiện có, thêm job compile thử code sinh ra (Go `go build`, Python import); actionlint sạch
- [x] **Step 8: Docs repo** (support-doc-writer) - `README.md` (cách consumer `buf generate` từ git tag/branch), `CLAUDE.md` ngắn
- [x] **Step 9: Review** (review-code + review-security song song) - đối chiếu docs, field nhạy cảm (NFR5/NFR6), sửa theo finding
- [x] **Step 10: Commit + PR** - commit theo nhóm (Conventional Commits) trên `feat/proto-contracts`, push, PR → `dev`, `gh pr checks --watch`; đỏ thì sửa và push lại; xanh hết thì merge vào `dev`, dừng (user tự test + merge `main`)

---

## 3. Verification Checklist
- [x] Local: `buf format -d --exit-code`, `buf lint`, `buf generate` sạch; Go build + Python import code sinh ra
- [x] `docker compose -f deploy/compose.yaml config -q` pass; actionlint sạch
- [x] CI trên PR xanh toàn bộ (format, lint, breaking, generate, compose, compile)
- [x] Manual check: mỗi RPC trong 4 bảng docs có trong proto, không thừa RPC ngoài docs

---

## 4. Completion Summary
- **Completed**: 2026-11-30 | **Deliverables**: 8 file `.proto` (35 RPC khớp 1:1 4 bảng docs), `buf.yaml`/`buf.gen.yaml`/`Makefile`/`.gitignore`, `taxonomy/skills.yaml` (208 kỹ năng B + 282 alias) + `taxonomy/generate_skills.py`, `deploy/` (Traefik v3 + ParadeDB 4 DB/role riêng + Jaeger), `.github/workflows/ci.yml` (7/7 checks xanh), `README.md`, `CLAUDE.md`, PR #1 đã merge vào `dev` (`3ec0143`).
- **Notes**: Branch ruleset/protection cho `main`/`dev` trả về HTTP 403 do repo private gói GitHub Free (cần GitHub Pro hoặc public repo). Chưa merge lên `main` để user tự kiểm tra.
