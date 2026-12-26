#!/usr/bin/env fish
# fish update-wallpapers-ghfast.fish [Desktop|Phone|Pad]
set -l groups Desktop Phone Pad
if test (count $argv) -gt 0
    if test (count $argv) -ne 1; or not contains -- "$argv[1]" $groups
        echo "用法：fish update-wallpapers-ghfast.fish [Desktop|Phone|Pad]" >&2
        exit 2
    end
    set groups "$argv[1]"
end

for tool in curl unzip sha256sum
    if not type -q $tool
        echo "缺少 $tool，请运行 sudo pacman -S --needed curl unzip coreutils" >&2
        exit 1
    end
end

set -l root "$HOME/图片/壁纸/robola-wallpapers"
set -l base https://github.com/gddagdda89/robola-wallpapers/releases/latest/download
set -g wallpaper_stage (mktemp -d /tmp/robola-wallpapers.XXXXXXXX)
or exit 1
function cleanup_wallpapers --on-event fish_exit
    if set -q wallpaper_pending[1]
        command rm -f -- "$wallpaper_pending"
    end
    if set -q wallpaper_stage[1]; and test -d "$wallpaper_stage"
        command rm -rf -- "$wallpaper_stage"
    end
end

cd "$wallpaper_stage"; or exit 1
function download_wallpaper_file -a url target
    curl -q -fsSL --proto '=https' --retry 3 --connect-timeout 15 --max-time 300 -o "$target" "$url"
end
function download_verified_archive -a url target digest
    echo "尝试 ghfast 加速下载 $target"
    if curl -q -fsSL --proto '=https' --connect-timeout 6 --max-time 150 \
            --speed-limit 65536 --speed-time 15 --max-filesize 268435456 \
            -o "$target" "https://ghfast.top/$url"
        if printf '%s  %s\n' "$digest" "$target" | sha256sum --check --status -
            echo "ghfast 校验通过：$target"
            return 0
        end
    end
    echo "ghfast 不可用或校验失败，切换到 GitHub 直连：$target" >&2
    download_wallpaper_file "$url" "$target"; or return 1
    printf '%s  %s\n' "$digest" "$target" | sha256sum --check -
end

# Always obtain the expected digests from the upstream release.
download_wallpaper_file "$base/SHA256SUMS" SHA256SUMS; or exit 1
for group in $groups
    echo "下载 $group.zip"
    set -l hash (awk -v file="$group.zip" '$2 == file {print $1}' SHA256SUMS)
    if test (count $hash) -ne 1; or not string match -qr '^[0-9a-f]{64}$' -- "$hash"
        echo "校验清单异常，未更改原图" >&2
        exit 1
    end
    download_verified_archive "$base/$group.zip" "$group.zip" "$hash"; or exit 1
    unzip -qj "$group.zip" 'Robola-Owl-*.png' -d "$group"; or exit 1
    set -l images "$group"/Robola-Owl-*.png
    test (count $images) -gt 0; or exit 1
    for image in $images
        test -s "$image"; and not test -L "$image"; or exit 1
    end
end

# Stage every selected archive before replacing any local image.
for group in $groups
    mkdir -p -- "$root/$group"; or exit 1
    for image in "$group"/Robola-Owl-*.png
        if not cmp -s -- "$image" "$root/$image"
            # /tmp can be a different filesystem. Rename a completed local copy.
            set -g wallpaper_pending (mktemp "$root/$group/.wallpaper.XXXXXXXX")
            or exit 1
            command cp -- "$image" "$wallpaper_pending"; or exit 1
            command mv -fT -- "$wallpaper_pending" "$root/$image"; or exit 1
            set -e wallpaper_pending
            echo "已更新 $image"
        end
    end
end
echo "同步完成 $root"
