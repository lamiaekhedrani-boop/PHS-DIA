#!/usr/bin/env bash
# Exécuter depuis le worktree applicatif, sur la pile de recette existante.
set -euo pipefail
umask 077
kc=phs-dia-lot1-keycloak-1
backend=phs-dia-lot1-backend-1
env_file=${1:-/tmp/phs-dia-lot2.env}
mode=${2:-all}
for service in "$kc" "$backend"; do
  test "$(docker inspect -f '{{ index .Config.Labels "com.docker.compose.project" }}' "$service")" = phs-dia-lot1
done
local_dir=$(mktemp -d)
remote_dir=$(docker exec "$kc" mktemp -d)
kcadm() {
  docker exec "$kc" /opt/keycloak/bin/kcadm.sh "$@" --config "$remote_dir/kcadm"
}
clean() {
  local previous=$?
  if [[ -n "${new_key:-}" ]]; then
    if ! kcadm delete "components/$new_key" -r phs-dia; then
      printf '%s\n' "Clé temporaire à retirer du realm isolé : $new_key" >&2
      return 1
    fi
    if [[ "$(active_key)" != "$original_key" ]]; then
      printf '%s\n' "La clé de signature d’origine n’a pas repris son statut actif." >&2
      return 1
    fi
    printf '%s\n' 'Clé active d’origine restaurée.'
  fi
  if [[ -s "$local_dir/original" ]]; then
    if ! kcadm update realms/phs-dia $(python3 -c '
import json, sys
for key, value in json.load(open(sys.argv[1])).items():
    print("-s", f"{key}={int(value)}")
' "$local_dir/original"); then
      printf '%s\n' "Échec de restauration du realm isolé, instantané des durées dans $local_dir/original" >&2
      return 1
    fi
  fi
  docker exec "$kc" sh -ec 'rm -f "$1/kcadm"; rmdir "$1"' sh "$remote_dir"
  rm -f "$local_dir/original" "$local_dir/browser.env"
  rmdir "$local_dir"
  return "$previous"
}
trap clean EXIT
docker exec "$kc" sh -ec '
  umask 077
  /opt/keycloak/bin/kcadm.sh config credentials --config "$1/kcadm" --server http://localhost:8080/iam --realm master --user "$KC_BOOTSTRAP_ADMIN_USERNAME" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD"
' sh "$remote_dir"
kcadm get realms/phs-dia --fields accessTokenLifespan,ssoSessionIdleTimeout,ssoSessionMaxLifespan > "$local_dir/original"
docker cp backend/tests/security_views_fixture.py "$backend:/tmp/security_views_fixture.py"

probe() {
  local trial=$1 access=$2 idle=$3 max=$4
  kcadm update realms/phs-dia -s "accessTokenLifespan=$access" -s "ssoSessionIdleTimeout=$idle" -s "ssoSessionMaxLifespan=$max"
  docker exec -e PYTHONPATH=/srv "$backend" python /tmp/security_views_fixture.py --admin-only > "$local_dir/browser.env"
  PHS_TEST_SESSION_LOT7=$trial node --env-file="$env_file" --env-file="$local_dir/browser.env" --test frontend/integration/auth.mjs
}
active_key() {
  kcadm get keys -r phs-dia | python3 -c 'import sys,json; print(json.load(sys.stdin)["active"]["RS256"])'
}
rotate() {
  local issuer active
  issuer=$(kcadm get realms/phs-dia --fields id | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')
  original_key=$(active_key)
  new_key=$(kcadm create components -r phs-dia -s "name=lot7-signing-${remote_dir##*/}" -s "parentId=$issuer" \
    -s providerId=rsa-generated -s providerType=org.keycloak.keys.KeyProvider \
    -s 'config.priority=["10000"]' -s 'config.algorithm=["RS256"]' -s 'config.enabled=["true"]' \
    -s 'config.active=["true"]' -i)
  active=$(active_key)
  test -n "$active"
  test "$original_key" != "$active"
  verify_key "$active"
}
verify_key() {
  local active=$1
  docker exec -e PYTHONPATH=/srv "$backend" python /tmp/security_views_fixture.py --admin-only > "$local_dir/browser.env"
  PHS_TEST_EXPECTED_KID=$active node --env-file="$env_file" --env-file="$local_dir/browser.env" --test frontend/integration/auth.mjs
}

case "$mode" in
  all) probe renew 15 120 240; probe idle 8 8 90; probe max 8 90 8 ;;
  renew) probe renew 15 120 240 ;;
  idle) probe idle 8 8 90 ;;
  max) probe max 8 90 8 ;;
  rotation) rotate ;;
  smoke) verify_key "$(active_key)" ;;
  *) printf '%s\n' 'Mode attendu : all, renew, idle, max, rotation ou smoke.' >&2; exit 2 ;;
esac
