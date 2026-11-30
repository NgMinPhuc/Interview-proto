# Plan 005: Sửa tag ParadeDB không tồn tại trong compose chung

- **Status**: Completed (user chọn 0.27.1-pg17, 2026-11-30)
- **Date**: 2026-11-30 | **Subagents**: không
- **Target Components**: `deploy/compose.yaml`, `deploy/.env.example`

---

## 1. Objective & Scope
`paradedb/paradedb:0.15.17-pg17` trả 404 trên Docker Hub nên profile `infra`/`full` không kéo được image. Đổi sang `0.27.1-pg17` (pg17 mới nhất, đã chạy thử healthy với Identity). Ngoài phạm vi: schema BM25 của AI-service (chưa có code).

---

## 2. Implementation Steps
- [x] **Step 1: Đổi tag** - mặc định trong `compose.yaml` và `.env.example`
- [x] **Step 2: Kiểm** - `docker compose config -q` (infra, full); tag tồn tại (Docker Hub 200)
- [x] **Step 3: Ship** - nhánh `fix/paradedb-image`, PR → `dev`, CI xanh, squash merge

---

## 3. Verification Checklist
- [x] `compose config -q` sạch; `docker pull` được image (đã kéo khi chạy plan 003)

---

## 4. Completion Summary
- **Completed**: 2026-11-30 | **Deliverables**: `deploy/compose.yaml`, `deploy/.env.example`
- **Notes**: Khi AI-service bắt đầu dùng `pg_search`, kiểm lại API của 0.27.x.
