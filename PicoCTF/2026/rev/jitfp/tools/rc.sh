#!/bin/sh
# Nap password cho ssh khong can sshpass (dung SSH_ASKPASS + setsid).
#   rc <lenh tren host>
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

exec setsid -w ssh -tt \
  -o StrictHostKeyChecking=no \
  -o UserKnownHostsFile=/dev/null \
  -o LogLevel=ERROR \
  -o ConnectTimeout=20 \
  -o NumberOfPasswordPrompts=1 \
  -p "$PORT" "$USER@$HOST" "$@"
