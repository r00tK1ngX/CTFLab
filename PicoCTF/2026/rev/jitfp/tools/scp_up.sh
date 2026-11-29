#!/bin/sh
# Upload 1 file len host:  scp_up.sh <local_path> <remote_dir>
HOST=xebec.cylabacademy.net
PORT=22976
USER=ctf-player
export SSHPASS='d65a1577'

ASK=/home/r00tK1ngX/.hermes/cache/scratch/askpass.sh
if [ ! -x "$ASK" ]; then
  printf '#!/bin/sh\nprintf "%%s\\n" "$SSHPASS"\n' > "$ASK"
  chmod 700 "$ASK"
fi

export SSH_ASKPASS="$ASK"
export SSH_ASKPASS_REQUIRE=force
export DISPLAY=:0

exec setsid -w scp -P "$PORT" \
  -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/dev/null \
  -o LogLevel=ERROR \
  -o ConnectTimeout=20 \
  -o NumberOfPasswordPrompts=1 \
  "$1" "$USER@$HOST:$2"
