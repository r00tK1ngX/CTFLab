#!/bin/sh
# JITFP - one-shot: SSH vao instance -> dump bang JIT -> phan tich -> in flag.
#
#   ./tools/solve.sh
#
# Yeu cau: instance dang chay, va tools/instance.env dung HOST/PORT/USER/SSHPASS.
set -e

D=$(cd "$(dirname "$0")/.." && pwd)
. "$D/tools/instance.env"

ASK="$D/tools/.askpass"
printf '#!/bin/sh\nprintf "%%s\\n" "$SSHPASS"\n' > "$ASK"
chmod 700 "$ASK"
export SSH_ASKPASS="$ASK" SSH_ASKPASS_REQUIRE=force DISPLAY=:0

mkdir -p "$D/artifacts"

echo "[*] instance: $USER@$HOST:$PORT"
echo "[*] dump bang JIT dang song (~36s) ..."
setsid -w ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
  -o LogLevel=ERROR -o ConnectTimeout=25 -o NumberOfPasswordPrompts=3 \
  -p "$PORT" "$USER@$HOST" 'cd ~ && python3 -' \
  < "$D/tools/solve_on_host.py" > "$D/artifacts/dump.txt" 2>"$D/artifacts/ssh.err" || {
    echo "[!] ssh loi:"; cat "$D/artifacts/ssh.err"; exit 1; }

echo "[*] phan tich ..."
python3 "$D/tools/analyze_dump.py" "$D/artifacts/dump.txt"
