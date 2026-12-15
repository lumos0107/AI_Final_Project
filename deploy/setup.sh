#!/usr/bin/env bash
# 리눅스 서버(Debian, Ubuntu) 한 대에 MCP 서버를 올린다. 서버에서 root로 한 번 실행한다.
#
#   sudo DIALOGUE_MCP_USERS_FILE=/root/users.txt bash deploy/setup.sh <서버의 공인 IP>
#
# users.txt에는 '이름=열쇠'를 한 줄에 하나씩 적는다(열쇠는 24자 이상).
# 끝나면 주소는 https://<IP를 -로 이은 것>.sslip.io/mcp 이다. 인증서는 Caddy가 받아 온다.
set -euo pipefail

IP="${1:?서버의 공인 IP를 적어 주세요}"
USERS_FILE="${DIALOGUE_MCP_USERS_FILE:?DIALOGUE_MCP_USERS_FILE에 열쇠 파일 경로를 적어 주세요}"
HOST="$(echo "$IP" | tr . -).sslip.io"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
APP=/opt/dialogue-mcp
DATA=/var/lib/dialogue-mcp
ELAN_VERSION=4.5.0

apt-get update
apt-get install -y curl ca-certificates git debian-keyring debian-archive-keyring apt-transport-https gnupg

# 메모리가 1GB인 서버에서 Lean이 떨어지지 않게 스왑 2GB를 둔다.
if ! swapon --show | grep -q /swapfile; then
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

id dialogue >/dev/null 2>&1 || useradd --system --create-home --home-dir "$APP" --shell /usr/sbin/nologin dialogue
mkdir -p "$APP/app" "$DATA"
cp -r "$REPO/src" "$REPO/pyproject.toml" "$REPO/uv.lock" "$REPO/README.md" "$APP/app/"
install -m 600 "$USERS_FILE" "$APP/users.txt"
chown -R dialogue:dialogue "$APP" "$DATA"

# uv, 파이썬 패키지, Lean을 서버 계정 아래에 깐다.
run() { sudo -u dialogue -H env PATH="$APP/.local/bin:$APP/.elan/bin:/usr/bin:/bin" "$@"; }
run sh -c 'curl -LsSf https://astral.sh/uv/install.sh | sh'
run sh -c "cd $APP/app && uv sync --frozen --no-dev"
run sh -c "curl -fsSL https://raw.githubusercontent.com/leanprover/elan/v${ELAN_VERSION}/elan-init.sh -o /tmp/elan-init.sh"
run sh -c "sed -i 's|/latest/download/elan-|/download/v${ELAN_VERSION}/elan-|g' /tmp/elan-init.sh && grep -q '/download/v${ELAN_VERSION}/elan-' /tmp/elan-init.sh"
run sh /tmp/elan-init.sh -y --default-toolchain none --no-modify-path
TOOLCHAIN="$(run sh -c "cd $APP/app && uv run --no-sync python -c 'from src.reason.lean import TOOLCHAIN; print(TOOLCHAIN)'")"
run elan toolchain install "$TOOLCHAIN"

sed "s|@APP@|$APP|g; s|@DATA@|$DATA|g" "$REPO/deploy/dialogue-mcp.service" > /etc/systemd/system/dialogue-mcp.service

# Caddy가 HTTPS를 맡고 안쪽 서버로 넘긴다.
if ! command -v caddy >/dev/null; then
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update && apt-get install -y caddy
fi
printf '%s {\n\treverse_proxy 127.0.0.1:8000\n}\n' "$HOST" > /etc/caddy/Caddyfile

systemctl daemon-reload
systemctl enable --now dialogue-mcp
systemctl restart caddy
echo "주소: https://$HOST/mcp"
echo "확인: curl https://$HOST/healthz"
