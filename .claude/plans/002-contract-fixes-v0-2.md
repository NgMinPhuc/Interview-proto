# Plan 002: Sửa hợp đồng sau review (Go import, RPC thiếu, field lệch docs)

- **Status**: Pending Approval
- **Date**: 2026-11-30 | **Subagents**: gryffindor: build-backend-dev ×2 (song song A/B), build-devops, support-doc-writer, review-code
- **Target Components**: `proto/**`, `README.md`, `CLAUDE.md`, `.github/workflows/ci.yml`, `deploy/`, `.claude/`; docs ngoài repo: `docs/{interview,cv,identity}-service/README.md`

---

## 1. Objective & Scope
Sửa các vấn đề review sau plan 001 để consumer dùng được proto: Go import, RPC FE cần, field trái POLICY/LLM_CALLS, enum trùng. Ngoài phạm vi: migrate consumer sang proto mới (plan riêng mỗi repo), merge `main`, tạo tag.

---

## 2. Implementation Steps
- [ ] **Step 1: Nhánh** - `feat/contract-fixes` từ `dev`; commit `.claude/` (settings + plans 001–002)
- [ ] **Step 2: Docs trước** (backup `.backup/`) - thêm `ListCvs`, `ListJds` (cv), `GetSession` (interview), `EnableUser` (identity) vào bảng RPC; ≤40 dòng/file
- [ ] **Step 3: Proto nhóm A** (`common`, `identity`, `interview`):
  - thêm `GetSession` (trạng thái + câu hỏi hiện tại + điểm), `EnableUser`
  - bỏ `StartSessionRequest.target_level`, `max_turns` (mức suy từ JD, 15 lượt cố định - POLICY)
  - bỏ `TurnGrading.feedback_summary`, `SessionReport.summary` (không có lời gọi LLM nào sinh ra - LLM_CALLS)
  - gộp `ai.GuardVerdict` + `interview.GuardStatus` → `common.GuardVerdict`
  - field bị bỏ thì `reserved` số + tên
- [ ] **Step 4: Proto nhóm B** (`ai`, `cv`):
  - thêm `ListCvs`, `ListJds` (phân trang `common.PageRequest`)
  - `UploadCvResponse` trả passage không có embedding (message riêng cho FE)
  - `SuggestImprovementsResponse.stage` → enum
  - comment rõ: AI gộp `previously_asked_card_ids` vào `SessionState.asked_card_ids`
- [ ] **Step 5: Cách consumer sinh code** - README: `buf.gen.yaml` mẫu cho Go (managed, `go_package_prefix` = module của consumer), Java, Python, TS; CI thêm bước sinh Go với override đó rồi `go build`
- [ ] **Step 6: Breaking so với `main`** - CI `buf breaking` so với `main` (bản đã phát hành) thay vì base PR; chưa có `buf.yaml` trên `main` thì skip có notice. Sửa `CLAUDE.md`: branch protection không bật được (gói Free), luồng nhánh theo quy ước
- [ ] **Step 7: Deploy** - `deploy/.env.example`; profile `infra` (traefik, paradedb, jaeger) để `docker compose --profile infra up` chạy được khi service chưa có image
- [ ] **Step 8: Review** (review-code) - đối chiếu docs/POLICY/LLM_CALLS, sửa theo finding
- [ ] **Step 9: Commit + PR** - Conventional Commits, push, PR → `dev`, `gh pr checks --watch`, đỏ thì sửa; xanh hết thì merge `dev`, dừng

---

## 3. Verification Checklist
- [ ] `make check` sạch local; `buf breaking --against '.git#branch=dev'` chỉ báo các thay đổi chủ ý ở Step 3–4
- [ ] Sinh Go với `go_package_prefix` giả lập consumer rồi `go build` pass
- [ ] `docker compose -f deploy/compose.yaml --profile infra config -q` pass
- [ ] CI trên PR xanh toàn bộ; mọi RPC trong docs ↔ proto khớp 1:1

---

## 4. Completion Summary
- **Completed**: YYYY-MM-DD | **Deliverables**: …
- **Notes**: Sau khi user merge `main`: tạo tag `v0.1.0` (README đã hướng dẫn pin tag).
