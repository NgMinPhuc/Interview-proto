# Single-EC2 On-Demand Demo Checklist

Target: 1 EC2 CPU instance (`m7i-flex.large`, 2 vCPU, 8 GB RAM, AWS Sydney `ap-southeast-2`, instance `i-0ad6f4b5cdf396065`), **on-demand only** (default STOPPED), server cost cap **<$20/mo**.

## Memory Budget (8 GB RAM)
`ai` 4g (`AI_MEM_LIMIT` default) · `paradedb` 1g · `identity` 1g (`-Xms256m -Xmx512m`) · `cv` 512m · `interview` 256m · `traefik` 256m · `jaeger` 256m · `client` 128m.

## Pre-Flight on EC2
1. Verify IAM role `thesis-demo-ec2-role` has Bedrock `InvokeModel`/`Converse`/`ApplyGuardrail` in `ap-southeast-2` (`au.`/`apac.`/`global.` profiles only; see `docs/01-docs/3-ai/LLM_CALLS.md`) + SSM. Leave `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` empty in `deploy/.env`.
2. `cp deploy/.env.example deploy/.env`, set `AWS_REGION=ap-southeast-2`, and replace every `[SECRET - MUST REPLACE IN PROD]`: DB passwords, `CV_ENCRYPTION_KEY` (`openssl rand -hex 32`), `INTERVIEW_ENCRYPTION_KEY` (`openssl rand -base64 32`), `INTERVIEW_SERVICE_CLIENT_SECRET`, single-quoted BCrypt `SERVICE_CLIENT_*_SECRET_HASH` + `ADMIN_BOOTSTRAP_*` (`Identity-service/scripts/hash-secret.sh`), `AI_BEDROCK_GUARDRAIL_ID` / `CV_BEDROCK_GUARDRAIL_ID` (`AI-service/scripts/setup-guardrails.sh`), and `EC2_INSTANCE_ID`.
3. Create `deploy/secrets/jwt_private.pem` (`chmod 600`) via `Identity-service/scripts/gen-jwt-key.sh`.
4. Log in to GHCR (`read:packages` PAT, never written to disk): `echo "$GHCR_PAT" | docker login ghcr.io -u <user> --password-stdin`.

## On-Demand Operations
- Start / check IP: `make server-up` · `make server-status`
- Deploy: `docker compose -f deploy/compose.yaml --profile full up -d` (`identity` healthy within 120s)
- Smoke test: `BASE_URL=http://<PUBLIC_IP> ./deploy/scripts/smoke-grpc-web.sh`
- Stop after demo: `make server-down`
- Cost guard: set AWS Budgets alert at **$20/mo** (80% actual / 100% forecasted); Bedrock spend is capped via `LLM_DAILY_BUDGET_USD=5.0`.
