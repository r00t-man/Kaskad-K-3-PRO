#!/usr/bin/env bash
# Real key-install Docker steps, fake CLI, service and package manager. No root or network.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PATH="$tmp:$PATH" TMPDIR="$tmp" GOAMNEZIA_DRY_RUN=0
cat >"$tmp/docker" <<'CMD'
#!/usr/bin/env bash
case "$1 $2" in
    "--version "*) echo "${RUNTIME:-Docker} version 27.0.0" ;;
    "info "*)
        echo attempt >>"$TMPDIR/info"
        [ "$(wc -l <"$TMPDIR/info")" -gt "${FAIL_COUNT:-0}" ] ;;
    "network ls") echo "${EXISTING:-}" ;;
    "network create")
        echo create >>"$TMPDIR/create"
        if [ -n "${NETWORK_ERROR:-}" ]; then echo "$NETWORK_ERROR PRIVATE" >&2; exit 1; fi ;;
    *) exit 99 ;;
esac
CMD
chmod +x "$tmp/docker"
source lib/deps.sh
source lib/docker.sh
source lib/keyinstall.sh
sleep() { :; }
id() { echo 0; }
systemctl() {
    case "$1" in
        is-active) echo "${SERVICE:-active}" ;;
        enable) echo enable >>"$tmp/enable" ;;
        *) echo unexpected >&2; return 99 ;;
    esac
}
apt-get() { echo "$APT_ERROR" >&2; return 1; }
_deps_quiet_check() { :; }
_deps_pkg_list() { echo docker.io; }
_deps_check_cmd() { [ -z "${APT_ERROR:-}" ]; }
docker_api_pin() { :; }
t() { echo "$1"; }
tf() { echo "$1"; }
failure() {
    local expected="docker:$1"
    if _gk_docker >"$tmp/stdout" 2>"$tmp/stderr"; then
        echo "Unexpected success for $expected" >&2; exit 1
    fi
    if [ "$GK_STEP" != "$expected" ] || [ -s "$tmp/stdout" ] || grep -q PRIVATE "$tmp/stderr"; then
        echo "Expected $expected, got $GK_STEP" >&2; exit 1
    fi
    echo "ok $expected"
}
FAIL_COUNT=4 _gk_docker
[ "$(wc -l <"$tmp/info")" -eq 5 ]
[ ! -e "$tmp/enable" ]
echo "ok slow daemon"
EXISTING=amnezia-dns-net _gk_docker
[ "$(wc -l <"$tmp/create")" -eq 1 ]
echo "ok existing network"
SERVICE=activating failure service
[ ! -e "$tmp/enable" ]
SERVICE=inactive failure service
[ "$(wc -l <"$tmp/enable")" -eq 1 ]
FAIL_COUNT=100 failure api
RUNTIME=podman failure podman
NETWORK_ERROR="Pool overlaps with other one on this address space" failure overlap
NETWORK_ERROR="failed to program iptables" failure firewall
NETWORK_ERROR="No space left on device" failure space
NETWORK_ERROR="other error" failure network
APT_ERROR="Could not get lock /var/lib/dpkg/lock" failure lock
APT_ERROR="Temporary failure resolving mirror" failure dns
APT_ERROR="No space left on device" failure space
APT_ERROR="Package docker.io not available" failure package
