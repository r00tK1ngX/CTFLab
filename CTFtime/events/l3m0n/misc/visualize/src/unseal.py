#!/usr/bin/env python3
"""CBI Records -- sealed file release tool.

Records seals any file that names a confidential source. The file is
sealed against two things: the name the source registered under, and the
evidence seal of the exhibit that established that name. Cite both and
the file is released. Cite anything else and it stays sealed.

Usage:
    python unseal.py [FILE.sealed] [--seal SEAL] [--name NAME] [--out DIR]

FILE defaults to the only *.sealed file in the current directory. Anything
not given on the command line is asked for. Needs Python 3.6 or later and
nothing outside the standard library.

How a file is sealed, for the record:

    seal        all whitespace removed, an L3m0n{...} wrapper removed,
                lowercased
    name        surrounding quotes and spaces removed, uppercased, every
                run of whitespace collapsed to one space
    passphrase  seal + "\\n" + name, UTF-8
    64 bytes  = scrypt(passphrase, salt, n, r, p), with the salt and the
                cost parameters taken from the file's header line
    bytes 0-31  are stretched with SHAKE-256 into the stream the contents
                are XORed with
    bytes 32-63 key an HMAC-SHA256 over the header and the sealed
                contents, which is checked before anything is released

The contents are a zip archive. Its files are written flat into the output
directory.
"""
import argparse
import glob
import hashlib
import hmac
import io
import json
import os
import re
import sys
import zipfile

MAGIC = b"CBI-RECORDS-SEALED/1\n"
TAG_LEN = 32
STREAM_LABEL = b"CBI-RECORDS-SEALED/1 stream\x00"
SCRYPT_MAXMEM = 1 << 30

# The cost Records seals at: 128 MiB of memory and about half a second of
# CPU per attempt, on purpose.
DEFAULT_N = 1 << 17
DEFAULT_R = 8
DEFAULT_P = 1

_WRAPPED = re.compile(r"l3m0n\{(.*)\}", re.IGNORECASE)
_QUOTES = "\"'“”‘’`"


class ReleaseRefused(Exception):
    """The seal and name cited do not open this file, or it is not one."""


def normalize_seal(text: str) -> str:
    s = "".join(text.split())
    m = _WRAPPED.fullmatch(s)
    if m:
        s = m.group(1)
    return s.lower()


def normalize_name(text: str) -> str:
    s = text.strip()
    while s and s[0] in _QUOTES:
        s = s[1:].strip()
    while s and s[-1] in _QUOTES:
        s = s[:-1].strip()
    return " ".join(s.upper().split())


def passphrase(seal: str, name: str) -> bytes:
    return (normalize_seal(seal) + "\n" + normalize_name(name)).encode("utf-8")


def derive(seal: str, name: str, salt: bytes, n: int, r: int, p: int):
    """(stream_key, mac_key) for one seal/name pair under one header."""
    out = hashlib.scrypt(passphrase(seal, name), salt=salt, n=n, r=r, p=p,
                         maxmem=SCRYPT_MAXMEM, dklen=64)
    return out[:32], out[32:]


def _xor_stream(data: bytes, stream_key: bytes) -> bytes:
    if not data:
        return b""
    stream = hashlib.shake_256(STREAM_LABEL + stream_key).digest(len(data))
    mixed = int.from_bytes(data, "big") ^ int.from_bytes(stream, "big")
    return mixed.to_bytes(len(data), "big")


def seal_contents(contents: bytes, seal: str, name: str, salt: bytes, meta: dict = None,
                  n: int = DEFAULT_N, r: int = DEFAULT_R, p: int = DEFAULT_P) -> bytes:
    header = dict(meta or {})
    header.update({"kdf": "scrypt", "n": n, "r": r, "p": p, "salt": salt.hex(),
                   "stream": "shake256", "mac": "hmac-sha256"})
    head = MAGIC + json.dumps(header, sort_keys=True).encode("utf-8") + b"\n"
    stream_key, mac_key = derive(seal, name, salt, n, r, p)
    body = _xor_stream(contents, stream_key)
    tag = hmac.new(mac_key, head + body, hashlib.sha256).digest()
    return head + body + tag


def read_header(blob: bytes):
    """(header, header_length) of a sealed file."""
    if not blob.startswith(MAGIC):
        raise ReleaseRefused("not a Records sealed file")
    end = blob.find(b"\n", len(MAGIC))
    if end < 0:
        raise ReleaseRefused("sealed file header is incomplete")
    try:
        header = json.loads(blob[len(MAGIC):end].decode("utf-8"))
    except ValueError:
        raise ReleaseRefused("sealed file header is unreadable")
    return header, end + 1


def open_contents(blob: bytes, seal: str, name: str) -> bytes:
    header, head_len = read_header(blob)
    if header.get("kdf") != "scrypt" or len(blob) < head_len + TAG_LEN:
        raise ReleaseRefused("sealed file is not in a form this tool opens")
    head, body, tag = blob[:head_len], blob[head_len:-TAG_LEN], blob[-TAG_LEN:]
    stream_key, mac_key = derive(seal, name, bytes.fromhex(header["salt"]),
                                 int(header["n"]), int(header["r"]), int(header["p"]))
    if not hmac.compare_digest(hmac.new(mac_key, head + body, hashlib.sha256).digest(), tag):
        raise ReleaseRefused("the seal and name cited do not open this file")
    return _xor_stream(body, stream_key)


def release(blob: bytes, seal: str, name: str, out_dir: str):
    """Open the file and write its contents into out_dir. Returns the paths
    written."""
    contents = open_contents(blob, seal, name)
    os.makedirs(out_dir, exist_ok=True)
    written = []
    with zipfile.ZipFile(io.BytesIO(contents)) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            base = os.path.basename(info.filename.replace("\\", "/"))
            if not base or base in (".", ".."):
                continue
            path = os.path.join(out_dir, base)
            with open(path, "wb") as f:
                f.write(z.read(info))
            written.append(path)
    return written


def _find_sealed_file() -> str:
    found = sorted(glob.glob("*.sealed"))
    if len(found) != 1:
        raise SystemExit("unseal: name the .sealed file to open (found %d here)" % len(found))
    return found[0]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Release a CBI Records sealed file.")
    ap.add_argument("file", nargs="?", help="the .sealed file")
    ap.add_argument("--seal", help="evidence seal of the exhibit that established the name")
    ap.add_argument("--name", help="the name the source registered under")
    ap.add_argument("--out", help="directory to release into")
    args = ap.parse_args(argv)

    path = args.file or _find_sealed_file()
    with open(path, "rb") as f:
        blob = f.read()
    try:
        header, _ = read_header(blob)
    except ReleaseRefused as e:
        print("unseal: %s: %s" % (path, e), file=sys.stderr)
        return 2

    print("CBI RECORDS -- SEALED FILE RELEASE")
    if header.get("record"):
        print("Record:  %s" % header["record"])
    asks = header.get("asks") or ["Evidence seal", "Registered name"]
    seal = args.seal if args.seal is not None else input("%s: " % asks[0])
    name = args.name if args.name is not None else input("%s: " % asks[1])
    out_dir = args.out or header.get("unpack_to") or os.path.splitext(os.path.basename(path))[0]

    try:
        written = release(blob, seal, name, out_dir)
    except ReleaseRefused as e:
        print("Release refused: %s." % e, file=sys.stderr)
        return 1
    print("Released to %s:" % out_dir)
    for p in written:
        print("  %s" % os.path.basename(p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
