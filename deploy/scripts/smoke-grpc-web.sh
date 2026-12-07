#!/usr/bin/env bash
# Minimal gRPC-web smoke check through Traefik (Plan 034).
# Usage:
#   BASE_URL=http://<EC2_PUBLIC_IP> ./deploy/scripts/smoke-grpc-web.sh
#
# Checks:
#   1. Traefik is reachable on BASE_URL (CORS preflight on IdentityService).
#   2. Internal-only RPCs (GetJwks, IssueServiceToken, PurgeUser, ai.SessionService)
#      are blocked at Traefik (HTTP 404).
#   3. Public gRPC-web routes respond with grpc-status header.

set -euo pipefail

BASE_URL="${BASE_URL:?Set BASE_URL, e.g. BASE_URL=http://54.254.230.110}"
BASE_URL="${BASE_URL%/}"

echo "==> 1. Checking CORS preflight on /identity.IdentityService/Login"
status="$(curl -s -o /dev/null -w '%{http_code}' -X OPTIONS \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type,x-grpc-web,authorization' \
  "${BASE_URL}/identity.IdentityService/Login")"
echo "    OPTIONS /identity.IdentityService/Login -> HTTP ${status}"
[[ "$status" == "200" || "$status" == "204" ]] || { echo "FAIL: expected 200/204"; exit 1; }

echo "==> 2. Verifying internal-only RPCs are blocked at Traefik (expect 404)"
for path in \
  "/identity.IdentityService/GetJwks" \
  "/identity.IdentityService/IssueServiceToken" \
  "/interview.InterviewService/PurgeUser" \
  "/cv.CvService/PurgeUser" \
  "/cv.CvService/PushSessionEvidence" \
  "/ai.SessionService/InitSession" \
  "/ai.KnowledgeService/EmbedTexts"; do
  code="$(curl -s -o /dev/null -w '%{http_code}' -X POST \
    -H 'Content-Type: application/grpc-web+proto' \
    "${BASE_URL}${path}")"
  echo "    POST ${path} -> HTTP ${code}"
  [[ "$code" == "404" ]] || { echo "FAIL: internal route ${path} returned ${code} instead of 404"; exit 1; }
done

echo "==> 3. Checking public gRPC-web endpoints respond (unauthenticated -> HTTP 200 + grpc-status)"
for path in \
  "/identity.IdentityService/Login" \
  "/interview.InterviewService/ListSessions" \
  "/cv.CvService/GetProfile" \
  "/ai.AdminService/ListDocuments"; do
  headers="$(printf '\x00\x00\x00\x00\x00' | curl -s -D - -o /dev/null -X POST \
    -H 'Content-Type: application/grpc-web+proto' \
    -H 'X-Grpc-Web: 1' \
    --data-binary @- \
    "${BASE_URL}${path}" | tr -d '\r')"
  http_line="$(echo "$headers" | head -n 1)"
  http_code="$(echo "$http_line" | awk '{print $2}')"
  grpc_status="$(echo "$headers" | grep -i '^grpc-status:' || true)"
  echo "    POST ${path} -> ${http_line} (${grpc_status:-no grpc-status})"
  if [[ "$http_code" != "200" ]]; then
    echo "FAIL: ${path} returned HTTP ${http_code:-unknown} instead of 200"
    exit 1
  fi
  if [[ -z "$grpc_status" ]]; then
    echo "FAIL: ${path} missing grpc-status header"
    exit 1
  fi
done

echo "==> Smoke routing checks passed. For full Register -> CreateSession -> 1 Turn,"
echo "    run the web client at ${BASE_URL}:3000 or grpcurl against the authenticated endpoints."
