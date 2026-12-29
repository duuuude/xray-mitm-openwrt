#!/bin/sh
set -eu

# The composite action does not forward UPSTREAM_URL. Use its verified
# entrypoint directly so the SDK can bypass an unavailable default mirror.
action=openwrt/gh-action-sdk@7fc2640243284ecc44f4a9c3f749a61746ee02cb
upstream=https://downloads.openwrt.org
target="$SDK_ARCH-$OPENWRT_RELEASE"
case "$target" in
    aarch64_generic-25.12.5)
        image=ghcr.io/openwrt/sdk@sha256:2f787eb8673ca6bd5b408154486590ad60770f3ac4e8a85de929cf3f76dbe24d
        ;;
    aarch64_cortex-a53-24.10.8)
        image=ghcr.io/openwrt/sdk@sha256:193c2f64565573cfe8b4a746759cf8bb0efa95c1d7ee4318832323e608d4ef4f
        ;;
    *)
        # Resolve optional manual targets once and run the resulting digest.
        case "$target" in
            *[!a-zA-Z0-9_.-]*|[.-]*) exit 1 ;;
        esac
        tag="ghcr.io/openwrt/sdk:$target"
        docker pull --platform linux/amd64 "$tag"
        image=$(docker image inspect --format '{{index .RepoDigests 0}}' "$tag")
        ;;
esac
printf '%s\n' "$image" | grep -Eq '^ghcr\.io/openwrt/sdk@sha256:[0-9a-f]{64}$'

tmp=$(mktemp -d "$RUNNER_TEMP/openwrt-sdk.XXXXXXXX")
trap 'sudo rm -rf -- "$tmp"' EXIT
curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 60 \
    "https://raw.githubusercontent.com/${action%@*}/${action#*@}/entrypoint.sh" \
    -o "$tmp/entrypoint.sh"
printf '%s  %s\n' e78cc3ca3ffe9a15d47096e2e9a2aa07399a22a77acdca31f4e5aef2fa0e6a9c \
    "$tmp/entrypoint.sh" | sha256sum -c -
chmod 644 "$tmp/entrypoint.sh"

# The SDK formats files in place and checks the Git diff as its build user.
# Give it a private checkout with history for LuCI version generation.
commit=$(git -C "$GITHUB_WORKSPACE" rev-parse HEAD)
git clone --quiet --no-local --no-checkout "$GITHUB_WORKSPACE" "$tmp/feed"
git -C "$tmp/feed" checkout --quiet --detach "$commit"
mkdir "$tmp/output"
sudo chown -R 1000:1000 "$tmp/feed" "$tmp/output"

docker run --rm --platform linux/amd64 --entrypoint /bin/bash \
    -e "UPSTREAM_URL=$upstream" -e BUILD_LOG -e FEEDNAME -e PACKAGES -e V -e INDEX \
    -v "$tmp/entrypoint.sh:/entrypoint.sh:ro" \
    -v "$tmp/feed:/feed" -v "$tmp/output:/artifacts" \
    "$image" /entrypoint.sh

test ! -e "$GITHUB_WORKSPACE/bin"
cp -R "$tmp/output/bin" "$GITHUB_WORKSPACE/bin"
printf 'SDK_ACTION=%s\nSDK_IMAGE=%s\nSDK_UPSTREAM=%s\n' \
    "$action" "$image" "$upstream" >> "$GITHUB_ENV"
