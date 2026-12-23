#!/bin/sh
# Run from the repository root with Docker and an isolated OpenWrt image argument.
set -e
img=${1:?provide a local OpenWrt test image}
docker run --pull=never --rm --network none -v "$PWD/luci-app-xray-mitm/root/usr/share/rpcd/ucode/xray-mitm.uc:/rpc.uc:ro" -v "$PWD/tests/private-directory.uc:/test.uc:ro" "$img" /bin/sh -ec 'sed "/^return { /d" /rpc.uc >/tmp/test.uc; cat /test.uc >>/tmp/test.uc; ucode /tmp/test.uc'
