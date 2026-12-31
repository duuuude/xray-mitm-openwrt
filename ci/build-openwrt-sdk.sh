#!/bin/sh
set -eu

# Use the verified entrypoint directly. Targets that need a download
# use the official upstream instead of the image's default mirror.
action=openwrt/gh-action-sdk@7fc2640243284ecc44f4a9c3f749a61746ee02cb
upstream=https://downloads.openwrt.org
target="$SDK_ARCH-$OPENWRT_RELEASE"
sdk_source=download
case "$target" in
    aarch64_generic-25.12.5)
        image=ghcr.io/openwrt/sdk@sha256:2f787eb8673ca6bd5b408154486590ad60770f3ac4e8a85de929cf3f76dbe24d
        sdk_source=image
        package_tool=staging_dir/host/bin/apk
        toolchain=toolchain-aarch64_generic_gcc-14.3.0_musl
        ;;
    aarch64_cortex-a53-24.10.8)
        image=ghcr.io/openwrt/sdk@sha256:193c2f64565573cfe8b4a746759cf8bb0efa95c1d7ee4318832323e608d4ef4f
        sdk_source=image
        package_tool=scripts/ipkg-build
        toolchain=toolchain-aarch64_cortex-a53_gcc-13.3.0_musl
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

# Both pinned images already contain their SDK. Running setup.sh again
# downloads the archive and overwrites the installed toolchain.
# Keep the pinned action's feed, formatting, build and indexing steps.
if [ "$sdk_source" = image ]; then
    setup='[ ! -f setup.sh ] || bash setup.sh'
    test "$(grep -Fxc "$setup" "$tmp/entrypoint.sh")" = 1
    sed '/^group "bash setup.sh"$/c\
group "Check bundled OpenWrt SDK"
/^\[ ! -f setup\.sh \] || bash setup\.sh$/c\
test -f Makefile\
test -x scripts/feeds\
test -x '"$package_tool"'\
test -x staging_dir/'"$toolchain"'/bin/aarch64-openwrt-linux-gcc\
grep -Fq ",'"$OPENWRT_RELEASE"')" include/version.mk\
echo "Using the SDK bundled in the pinned image"
' "$tmp/entrypoint.sh" >"$tmp/bundled.sh"
    grep -Fqx 'echo "Using the SDK bundled in the pinned image"' "$tmp/bundled.sh"
    if grep -Fqx "$setup" "$tmp/bundled.sh"; then exit 1; fi
    mv "$tmp/bundled.sh" "$tmp/entrypoint.sh"
    chmod 644 "$tmp/entrypoint.sh"
fi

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
printf 'SDK_ACTION=%s\nSDK_IMAGE=%s\nSDK_UPSTREAM=%s\nSDK_SOURCE=%s\n' \
    "$action" "$image" "$upstream" "$sdk_source" >> "$GITHUB_ENV"
