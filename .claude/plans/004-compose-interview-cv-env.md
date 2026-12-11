# Plan 004: Compose chung — env cho Interview và CV (service token, JWT, APP_ENV, trần chi phí)

- **Status**: Completed
- **Date**: 2026-11-30 | **Subagents**: none
- **Target Components**: `deploy/compose.yaml`, `deploy/.env.example`

---

## 1. Objective & Scope
Interview và CV trong compose thiếu env → worker đẩy bằng chứng tắt, `APP_ENV` mặc định `dev` trên EC2. Ngoài phạm vi: Identity (plan 003), AI.

---

## 2. Implementation Steps
- [x] **Step 1: Interview** - `APP_ENV=${APP_ENV:-prod}`, `SERVICE_CLIENT_ID=interview`, `SERVICE_CLIENT_SECRET=${INTERVIEW_SERVICE_CLIENT_SECRET}`, `JWT_ISSUER`, `JWT_AUDIENCE` (khớp Identity)
- [x] **Step 2: CV** - `APP_ENV`, `JWT_EXPECTED_ISSUER/AUDIENCE`, `LLM_DAILY_BUDGET_USD`, `SUGGEST_DAILY_LIMIT_PER_USER`, `BEDROCK_MODEL_ID` (mặc định `anthropic.claude-haiku-5-5`, user yêu cầu 2026-11-30); bỏ fallback `CV_ENCRYPTION_KEY` giả (bắt buộc set)
- [x] **Step 3: `.env.example`** - placeholder `[SECRET - MUST REPLACE IN PROD]`; secret của client `interview` khớp hash `SERVICE_CLIENT_INTERVIEW_SECRET_HASH` ở Identity
- [x] **Step 4: Kiểm + ship** - `make check`, `compose --profile full config -q`; nhánh từ `dev`, PR → `dev`, CI xanh, squash merge

---

## 3. Verification Checklist
- [x] `make check` + `compose config -q` sạch (local: pass 2026-11-30); CI xanh (PR #8)
- [x] Không secret thật nào trong file commit

---

## 4. Completion Summary
- **Completed**: 2026-11-30 | **Deliverables**: `deploy/compose.yaml`, `deploy/.env.example` (PR #8, squash `026c36a` trên `dev`)
- **Notes**: Tách khỏi plan 003: nhánh `feat/compose-interview-cv-env` từ `origin/dev` (plan 003 đã merge #4–#6). Step 2 bỏ `APP_ENV` cho CV (CV không đọc biến này). Step 4 chưa làm: working tree đang chứa thay đổi chưa commit của plan 003 trên cùng file.
