#!/bin/sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
project_dir=$(CDPATH= cd -- "$script_dir/.." && pwd)

PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/ci/validate_release.py" "$project_dir"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_passwall2.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_certificates.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_config.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_ctl.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_installer.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_promotion_artifact.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_signed_feed.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_sdk_signing.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_release_preflight.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_start_pr.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_roadmap_state.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_coordination_state.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_pr_evidence.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_check_pr.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_startup.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_package_matrix.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_router_dns_fallback.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_router_backup_guard.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_apk_config_delta.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_work_handoff_contract.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_work_report_handoff.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_review_handoff_v2.py"
PYTHONDONTWRITEBYTECODE=1 python3 "$project_dir/tests/test_lab_sign_v045.py"

for relative in \
	ci/build-openwrt-sdk.sh \
	xray-mitm/files/etc/init.d/xray-mitm \
	xray-mitm/files/usr/libexec/xray-mitm-check \
	xray-mitm/files/usr/libexec/xray-mitm/cert \
	xray-mitm/files/usr/libexec/xray-mitm/check \
	xray-mitm/files/usr/libexec/xray-mitm/common.sh \
	xray-mitm/files/usr/libexec/xray-mitm/config \
	xray-mitm/files/usr/libexec/xray-mitm/passwall2 \
	xray-mitm/files/usr/sbin/xray-mitmctl \
	install.sh \
	scripts/release-preflight.sh \
	scripts/start-pr.sh \
	scripts/check-pr.sh \
	scripts/verify-github-remote.sh \
	scripts/verify-roadmap-state.sh \
	scripts/router-local-test.sh \
	scripts/router-backup-guard.sh \
	scripts/check-release-version.sh \
	scripts/release-notes.sh \
	scripts/router-dns-fallback.sh \
	scripts/router-dns-fallback/init.d-xray-mitm-dns \
	scripts/sign-apk-index.sh \
	scripts/verify-promotion-artifact.sh \
	ci/test-init-enable.sh
do
	sh -n "$project_dir/$relative"
done

sh "$project_dir/ci/test-init-enable.sh"

node_bin=${NODE_BIN:-}
if [ -z "$node_bin" ]; then
	node_bin=$(command -v node 2>/dev/null || true)
elif ! command -v "$node_bin" >/dev/null 2>&1 && [ ! -x "$node_bin" ]; then
	node_bin=''
fi

if [ -n "$node_bin" ]; then
	"$node_bin" --check "$project_dir/luci-app-xray-mitm/htdocs/luci-static/resources/view/xray-mitm/overview.js"
	"$node_bin" --check "$project_dir/luci-app-xray-mitm/htdocs/luci-static/resources/xray-mitm/state.js"
	"$node_bin" --check "$project_dir/luci-app-xray-mitm/htdocs/luci-static/resources/xray-mitm/ui.js"
	"$node_bin" "$project_dir/tests/test_frontend_state.js"
	printf '%s\n' 'Shell and LuCI JavaScript syntax checks passed.'
else
	printf '%s\n' 'Shell syntax checks passed; LuCI JavaScript syntax check skipped (set NODE_BIN to a Node.js executable).'
fi
