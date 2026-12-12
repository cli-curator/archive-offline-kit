#!/bin/sh
# archive-offline-kit 安装脚本
#
# 用法：
#   sh install.sh                 # 装到 /opt/archive-kit，命令进 /usr/local/bin
#   sh install.sh $HOME/.local    # 免 root，命令进 $HOME/.local/bin
#
# 做的事：解包 7z 与 CPython，装命令，跑自检。任一步失败立即退出。

set -e

PREFIX="${1:-/opt/archive-kit}"
BINDIR="${BINDIR:-}"
if [ -z "$BINDIR" ]; then
  if [ "$PREFIX" = "/opt/archive-kit" ] && [ -w /usr/local/bin ] 2>/dev/null; then
    BINDIR=/usr/local/bin
  else
    BINDIR="$PREFIX/bin"
  fi
fi

HERE=$(cd "$(dirname "$0")" && pwd)
UP="$HERE/upstream"
SEVENZ="7z2606-linux-x64.tar.xz"
CPY="cpython-3.12.16+20261210-x86_64-unknown-linux-gnu-install_only.tar.gz"

say() { printf '==> %s\n' "$*"; }
ok()  { printf '[ok] %s\n' "$*"; }
die() { printf '[x] %s\n' "$*" >&2; exit 1; }

# ---------- 0. 平台检查 ----------
say "检查平台"
[ "$(uname -s)" = "Linux" ] || die "只支持 Linux，当前是 $(uname -s)"
[ "$(uname -m)" = "x86_64" ] || die "只支持 x86_64，当前是 $(uname -m)"
ok "Linux x86_64"

# ---------- 1. 找上游文件 ----------
[ -f "$UP/$SEVENZ" ] || die "缺少 $UP/$SEVENZ（包不完整，重新下载）"
[ -f "$UP/$CPY" ]    || die "缺少 $UP/$CPY（包不完整，重新下载）"
ok "上游文件齐全"

# ---------- 2. 校验和 ----------
if [ -f "$HERE/SHA256SUMS.txt" ] && command -v sha256sum >/dev/null 2>&1; then
  say "核对上游文件哈希"
  ( cd "$UP" && sha256sum -c "$HERE/SHA256SUMS.txt" --quiet ) \
    || die "哈希不一致：文件可能在传输中损坏。请重新下载，不要继续安装"
  ok "与上游官方发布一致"
else
  say "跳过哈希校验（没有 sha256sum 或 SHA256SUMS.txt）"
fi

# ---------- 3. 解包 ----------
say "解包到 $PREFIX"
mkdir -p "$PREFIX" "$BINDIR"
rm -rf "$PREFIX/7z" "$PREFIX/python"
mkdir -p "$PREFIX/7z" "$PREFIX/python"

tar -xJf "$UP/$SEVENZ" -C "$PREFIX/7z" || die "7z 解包失败（需要 tar 支持 xz）"
tar -xzf "$UP/$CPY"   -C "$PREFIX/python" || die "CPython 解包失败"
chmod +x "$PREFIX/7z/7zz" "$PREFIX/7z/7zzs"
ok "解包完成"

# ---------- 4. 装命令 ----------
say "写入命令到 $BINDIR"
# 先删再写：若目标是符号链接，直接用 > 会穿透链接覆盖链接指向的真实文件
rm -f "$BINDIR/7z" "$BINDIR/7zz" "$BINDIR/7zzs" "$BINDIR/python3.12"
printf '#!/bin/sh\nexec "%s/7z/7zz" "$@"\n' "$PREFIX" > "$BINDIR/7z"
printf '#!/bin/sh\nexec "%s/7z/7zz" "$@"\n' "$PREFIX" > "$BINDIR/7zz"
printf '#!/bin/sh\nexec "%s/7z/7zzs" "$@"\n' "$PREFIX" > "$BINDIR/7zzs"
printf '#!/bin/sh\nexec "%s/python/python/bin/python3.12" "$@"\n' "$PREFIX" > "$BINDIR/python3.12"
chmod +x "$BINDIR/7z" "$BINDIR/7zz" "$BINDIR/7zzs" "$BINDIR/python3.12"
ok "7z / 7zz / 7zzs / python3.12"

# ---------- 5. 自检 ----------
say "跑自检"
if [ -f "$HERE/test_toolchain.py" ]; then
  "$PREFIX/python/python/bin/python3.12" "$HERE/test_toolchain.py" "$PREFIX" || die "自检失败"
else
  "$BINDIR/7z" >/dev/null 2>&1 || die "7z 不可执行"
  "$BINDIR/python3.12" -V || die "python3.12 不可执行"
  ok "基础检查通过（未找到 test_toolchain.py，跳过完整自检）"
fi

# ---------- 6. 收尾 ----------
case ":$PATH:" in
  *":$BINDIR:"*) ;;
  *) printf '\n提示：%s 不在 PATH 里，加到 ~/.profile：\n  export PATH="%s:$PATH"\n' "$BINDIR" "$BINDIR" ;;
esac

printf '\n全部装好。\n'
printf '  安装位置  %s\n' "$PREFIX"
printf '  命令目录  %s\n' "$BINDIR"
printf '  试一下    7z | python3.12 -V\n'
