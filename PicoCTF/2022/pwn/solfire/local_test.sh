#!/usr/bin/env bash
# Chạy harness 1.8.11 y hệt bản remote nhưng LOCAL, có in log runtime (đã patch main.rs)
# => thấy được đúng TransactionError + "Program log:" của cả solve program và solfire.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SO="${1:-$HERE/solve/out/solve.so}"
PORT="${PORT:-8080}"
LOG=/tmp/solfire_harness.log

pkill -f "harness_local/target/release/solfire" 2>/dev/null
sleep 0.5
setsid env FLAG='picoCTF{local_test_flag}' "$HERE/harness_local/target/release/solfire" > "$LOG" 2>&1 < /dev/null &
for i in $(seq 1 20); do
  (exec 3<>/dev/tcp/127.0.0.1/$PORT) 2>/dev/null && break
  sleep 0.5
done

/usr/bin/python3 "$HERE/driver.py" 127.0.0.1 "$PORT" "$SO"
echo "=========== HARNESS LOG (runtime) ==========="
sed -n '/=== TX RESULT ===/,/=== END TX RESULT ===/p' "$LOG" | head -80
echo "=========== END ==========="
