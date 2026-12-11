# Single-EC2 On-Demand Demo Checklist (Plan 034)

Target: 1 EC2 CPU instance (`m7i-flex.large`, 2 vCPU, 8 GB RAM, `ap-northeast-1` (Tokyo, instance `i-0320125262fa627d1`)), **on-demand only** (default STOPPED, no scheduled auto-start), server cost cap **<$20**.

## 1. Status of `AWS_TEST_BUGS.md` (2026-12-02)
| Bug | Summary | Status |
|---|---|---|
| Bug 1 | `ai` missing `APP_ENV` | Fixed in `deploy/compose.yaml` (`APP_ENV: prod`) |
| Bug 2 | `ai` missing `/models/Qwen3-Embedding-0.6B` | Fixed (`EMBED_MODEL_PATH=Qwen/Qwen3-Embedding-0.6B`, `HF_HOME=/models/hf_cache`, volume `ai_models`) |
| Bug 3 | `interview` did not auto-migrate DB | Fixed (`AUTO_MIGRATE=true`) |
| Bug 4 | `claude-haiku-5-5` AccessDenied | Fixed (`CLAUDE_FAST_MODEL_ID=global.anthropic.claude-haiku-4-5-20251001-v1:0`) |
| Bug 5 | Cohere Rerank missing in `ap-southeast-1` | Fixed (`BEDROCK_RERANK_REGION=ap-northeast-1`) |
| Bug 6 | `t3.large` not Free Tier eligible | Fixed (use `m7i-flex.large`, 2 vCPU, 8 GB RAM) |
| Bug 7 | GHCR private (403) | Mitigated: `docker login ghcr.io` with PAT (`read:packages`) on EC2 |
| Bug 8 | `client` missing from compose | Fixed (`client` service added under `--profile full`) |

## 2. Memory Budget (`m7i-flex.large` — 8 GB RAM)
- `ai`: `3g` (Qwen3-Embedding-0.6B + FastAPI/gRPC)
- `paradedb`: `1g`
- `identity`: `1g` (`JAVA_TOOL_OPTIONS=-Xms256m -Xmx512m`)
- `cv`: `512m`
- `interview`: `256m`
- `traefik`: `256m`
- `jaeger`: `256m`
- `client`: `128m`
- **Total limit**: ~6.4 GB (leaves ~1.2 GB headroom for OS + Docker).

## 3. Pre-Flight on EC2
1. Verify IAM Instance Role (`thesis-demo-ec2-role`) has Bedrock InvokeModel/Converse/ApplyGuardrail (`ap-southeast-1` + `ap-northeast-1` for Cohere Rerank) and SSM permissions. Leave `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` empty in `deploy/.env`.
2. Copy `deploy/.env.example` to `deploy/.env` and replace every `[SECRET - MUST REPLACE IN PROD]`:
   - Postgres + per-service DB passwords
   - `CV_ENCRYPTION_KEY` (`openssl rand -hex 32`)
   - `INTERVIEW_SERVICE_CLIENT_SECRET` and `SERVICE_CLIENT_*_SECRET_HASH` (single-quoted BCrypt hashes)
   - `ADMIN_BOOTSTRAP_EMAIL` / `ADMIN_BOOTSTRAP_PASSWORD_HASH`
   - `AI_BEDROCK_GUARDRAIL_ID`, `CV_BEDROCK_GUARDRAIL_ID` (from `AI-service/scripts/setup-guardrails.sh`)
3. Place JWT private key at `deploy/secrets/jwt_private.pem` (`chmod 600`).
4. Login to GHCR: `echo "$GHCR_PAT" | docker login ghcr.io -u <user> --password-stdin`.

## 4. On-Demand Operations
- Start EC2: `make server-up` (default state is STOPPED)
- Check state/IP: `make server-status`
- Bring up stack on EC2: `docker compose -f deploy/compose.yaml --profile full up -d`
- Smoke routing: `BASE_URL=http://<PUBLIC_IP> ./deploy/scripts/smoke-grpc-web.sh`
- Stop EC2 immediately after demo: `make server-down`

## 5. Legacy Schedule Cleanup & Budget Alert (Requires User Approval)
- Inspect old schedules: `./deploy/scripts/ec2-control.sh list-schedules`
- Delete `thesis-demo-start-12pm` and `thesis-demo-stop-18pm` after approval:
  `./deploy/scripts/ec2-control.sh delete-schedules --confirm`
- Set an AWS Budgets monthly alert at **$20** (80% actual / 100% forecasted) via AWS Console or `aws budgets create-budget`.

## 6. Estimated Cost (On-Demand Demo)
| Item | Rate (`ap-northeast-1`) | Est. Demo Usage | Est. Cost |
|---|---|---|---|
| EC2 `m7i-flex.large` | ~$0.088/hr (or Free Tier) | ~20 hrs/month on-demand | ~$0–$1.76 |
| EBS gp3 (30 GB) | ~$0.096/GB-mo | 1 month | ~$2.88 |
| Public IPv4 (when running) | $0.005/hr | ~20 hrs | ~$0.10 |
| **Server subtotal** | | | **~$3–$5 (< $20 cap)** |
| Bedrock API (Haiku 4.5, gpt-oss-120b verifier, Amazon Rerank, Guardrails) | Pay-per-token | Small smoke/demo (`LLM_DAILY_BUDGET_USD=5.0`) | Tracked separately (NFR4) |
