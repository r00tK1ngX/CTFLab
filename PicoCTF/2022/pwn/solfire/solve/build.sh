#!/usr/bin/env bash
# Build solve.c -> solve.so cho Solana SBF (bpfel+solana) bằng bpf-tools v1.23 (era solana 1.9/1.10)
# Tương thích loader solana-program-test 1.8.11 mà harness dùng.
set -euo pipefail

TOOLS="${TOOLS:-$HOME/.solana-bpf-tools}"
SDK="${SDK:-/tmp/bpf-sdk/bpf-sdk}"
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="${1:-solve.c}"
NAME="${2:-$(basename "$SRC" .c)}"
OUT="$HERE/out"

CLANG="$TOOLS/llvm/bin/clang"
LLD="$TOOLS/llvm/bin/ld.lld"
OBJCOPY="$TOOLS/llvm/bin/llvm-objcopy"
COMPILER_BUILTINS="$(ls "$TOOLS"/rust/lib/rustlib/bpfel-unknown-unknown/lib/libcompiler_builtins-*.rlib | head -1)"

mkdir -p "$OUT"

# flags lấy đúng theo $SDK/c/bpf.mk (solana 1.9.13)
"$CLANG" \
  -Werror -O2 -fno-builtin \
  -std=c17 \
  -isystem "$SDK/c/inc" \
  -isystem "$TOOLS/llvm/lib/clang/13.0.0/include" \
  -target bpf \
  -fPIC \
  -march=bpfel+solana \
  -c "$HERE/$SRC" \
  -o "$OUT/$NAME.o"

"$LLD" \
  -z notext \
  -shared \
  --Bdynamic \
  "$SDK/c/bpf.ld" \
  --entry entrypoint \
  -L "$TOOLS/llvm/lib" \
  -lc \
  "$COMPILER_BUILTINS" \
  "$OUT/$NAME.o" \
  -o "$OUT/$NAME.so"

"$OBJCOPY" --strip-all "$OUT/$NAME.so" "$OUT/$NAME-stripped.so"
mv "$OUT/$NAME-stripped.so" "$OUT/$NAME.so"

file "$OUT/$NAME.so" 2>/dev/null || true
ls -la "$OUT/$NAME.so"
echo "[+] built $OUT/$NAME.so"
