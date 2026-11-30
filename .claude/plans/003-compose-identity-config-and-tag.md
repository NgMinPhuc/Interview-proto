# Plan 003: Compose chung đủ cấu hình cho Identity + kéo image GHCR + tag `v0.1.0`

- **Status**: In Progress (user duyệt 2026-11-30: "chia các subagent và làm luôn đi")
- **Date**: 2026-11-30 | **Subagents**: gryffindor build-devops, review-security (qua general-purpose + file agent plugin)
- **Target Components**: `deploy/compose.yaml`, `deploy/.env.example`, `deploy/secrets/.gitkeep` (mới), `.gitignore`, `README.md`

---

## 1. Objective & Scope
Service `identity` trong `deploy/compose.yaml` hiện không có khoá JWT, `JWT_KEY_ID`, hash service client, admin bootstrap → ở profile `prod` sẽ dừng ngay khi khởi động. Image GHCR private nên EC2 phải đăng nhập. Sau khi user merge `dev` → `main`, gắn tag `v0.1.0`. Ngoài phạm vi: cấu hình Interview/AI/CV (chưa có image), đổi proto.

---

## 2. Implementation Steps
- [x] **Step 1: Khoá JWT** - mount read-only `./secrets/jwt_private.pem:/run/secrets/jwt_private.pem`; `secrets/` git-ignore (giữ `.gitkeep`); env `JWT_PRIVATE_KEY_PATH`, `JWT_KEY_ID`; README trỏ `Identity-service/scripts/gen-jwt-key.sh`
- [x] **Step 2: Env Identity** - `SPRING_PROFILES_ACTIVE=prod`, `SERVICE_CLIENT_{INTERVIEW,CV,AI}_SECRET_HASH`, `ADMIN_BOOTSTRAP_{EMAIL,PASSWORD_HASH,DISPLAY_NAME}` (Identity plan 006); `.env.example` thêm placeholder `[SECRET - MUST REPLACE IN PROD]`, ghi chú đặt hash BCrypt trong nháy đơn
- [x] **Step 3: Healthcheck** - `identity` có healthcheck `/actuator/health`, `start_period` 120s (máy yếu khởi động 70–98s); Traefik chỉ route khi healthy nếu cấu hình cho phép
- [x] **Step 4: GHCR** - README mục "Deploy EC2": `echo $PAT | docker login ghcr.io -u <user> --password-stdin` với PAT chỉ `read:packages`; không ghi token vào file
- [x] **Step 5: Kiểm** (2026-11-30: chạy thật infra + identity image local → healthy 70s; Login qua Traefik gRPC-web 200, grpc-status 0, CORS đúng; GetJwks bị Traefik chặn 404) - `make check`, `docker compose -f deploy/compose.yaml --profile full config -q`; chạy thật `--profile infra` + `identity` (Docker bật): health UP, Traefik gRPC-web gọi được `/identity.IdentityService/Login`
- [ ] **Step 6: Ship** - nhánh `feat/compose-identity-config` từ `dev`, PR → `dev`, CI xanh, squash merge
- [ ] **Step 7: Tag `v0.1.0`** - **chờ user merge `dev` → `main`**; tag trên commit `main`, push tag; báo SHA cho Identity plan 007 và Client plan 004

---

## 3. Verification Checklist
- [ ] `make check` + `compose config -q` (infra, full) sạch; CI xanh
- [ ] Gọi `Login` qua Traefik (gRPC-web, cổng 80) thành công
- [ ] Không file secret nào bị commit (`git ls-files deploy/secrets`)

---

## 4. Completion Summary
- **Completed**: | **Deliverables**:
- **Notes**:
