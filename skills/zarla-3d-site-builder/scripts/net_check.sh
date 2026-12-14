#!/usr/bin/env bash
# Can this workspace reach the addresses the build needs?
# Usage: bash net_check.sh [extra-url ...]
#   Always checks Zarla's upload host and the Pexels photo host.
#   Pass the Higgsfield addresses too once you have them: the host in a finished
#   film's download URL, and the host in a media_upload upload_url.
# A "blocked" answer means the chat's own settings stop this workspace from reaching
# that host. The person allows it in their Claude settings, then usually needs a NEW chat.
urls=("https://uploads.zarla.com/" "https://images.pexels.com/" "$@")
blocked=()
for u in "${urls[@]}"; do
  host=$(echo "$u" | sed -E 's#^https?://([^/:?]+).*#\1#')
  read -r code connect <<<"$(curl -sS -o /dev/null -w "%{http_code} %{http_connect}" --max-time 12 "$u" 2>/dev/null)"
  # any HTTP answer from the host itself (even 400/403/404) means the network path is open;
  # 000 means no connection; a proxy refusal usually shows as 403 with a proxy message, so test that too
  body=$(curl -sS --max-time 12 "$u" 2>&1 | head -c 400)
  if [[ "$code" == "000" || "$connect" == "403" || "$connect" == "407" ]] || echo "$body" | grep -qiE "blocked-by-allowlist|not in allowlist|proxy.*(denied|blocked)|host_not_allowed"; then
    echo "NOT REACHED $host"
    blocked+=("$host")
  else
    echo "reachable   $host (HTTP $code)"
  fi
done
if [ ${#blocked[@]} -gt 0 ]; then
  echo
  echo "If these host names are right, the chat's settings are most likely blocking them."
  echo "Ask the person to allow these exact hosts for code execution (Settings > Capabilities,"
  echo "the domain allowlist; on Team/Enterprise an owner changes it under Organization settings),"
  echo "then start a new chat and carry on there:"
  printf '  %s\n' "${blocked[@]}"
fi
