#!/usr/bin/env python3
import json
import os
import re
import struct
import zipfile

IMG_PATH = os.path.join(os.path.dirname(__file__), "src", "omnitrix_backup.img")
ZIP_PATH = os.path.join(os.path.dirname(__file__), "src", "omnitrix_backup.zip")


def load_image() -> bytes:
    """Load the FAT16 backup image from src/ (extracting from zip if absent)."""
    if not os.path.exists(IMG_PATH) and os.path.exists(ZIP_PATH):
        with zipfile.ZipFile(ZIP_PATH, "r") as zf:
            zf.extract("omnitrix_backup.img", os.path.dirname(IMG_PATH))
    with open(IMG_PATH, "rb") as f:
        return f.read()


def parse_fat16_root(img: bytes):
    """Parse FAT16 BPB and enumerate active + deleted root directory entries with LFN."""
    bytes_per_sec, sec_per_clus, res_secs, num_fats, root_entries = struct.unpack_from("<HBHBH", img, 11)
    secs_per_fat, = struct.unpack_from("<H", img, 22)

    fat_start = res_secs * bytes_per_sec
    root_start = fat_start + num_fats * secs_per_fat * bytes_per_sec
    root_size = root_entries * 32
    data_start = root_start + root_size
    clus_size = bytes_per_sec * sec_per_clus

    def read_cluster_chain(start_clus: int, size: int, deleted: bool) -> bytes:
        if deleted:
            # For deleted FAT16 entries, FAT chain is zeroed; read contiguous clusters from start_clus
            num_clus = (size + clus_size - 1) // clus_size
            out = bytearray()
            for c in range(start_clus, start_clus + num_clus):
                off = data_start + (c - 2) * clus_size
                out.extend(img[off : off + clus_size])
            return bytes(out[:size])

        out = bytearray()
        clus = start_clus
        while 2 <= clus < 0xFFF8 and len(out) < size:
            off = data_start + (clus - 2) * clus_size
            out.extend(img[off : off + clus_size])
            clus, = struct.unpack_from("<H", img, fat_start + clus * 2)
        return bytes(out[:size])

    entries = []
    lfn_parts = []
    for i in range(root_entries):
        ent = img[root_start + i * 32 : root_start + (i + 1) * 32]
        first = ent[0]
        if first == 0x00:
            break
        attr = ent[11]
        if attr == 0x0F:
            # VFAT LFN entries appear in reverse order right before the 8.3 entry
            # (deleted LFN entries overwrite byte 0 with 0xE5, so use order rather than seq)
            raw = ent[1:11] + ent[14:26] + ent[28:32]
            part = raw.decode("utf-16-le", errors="ignore").split("\x00", 1)[0]
            lfn_parts.append(part)
            continue

        if attr & 0x08:  # Volume label
            lfn_parts.clear()
            continue

        deleted = first == 0xE5
        short_name = (b"_" if deleted else bytes([first])) + ent[1:8]
        ext = ent[8:11]
        s_name = short_name.decode("ascii", errors="ignore").rstrip()
        s_ext = ext.decode("ascii", errors="ignore").rstrip()
        fallback_name = f"{s_name}.{s_ext}" if s_ext else s_name

        if lfn_parts:
            full_name = "".join(reversed(lfn_parts))
            lfn_parts.clear()
        else:
            full_name = fallback_name

        start_clus, size = struct.unpack_from("<HI", ent, 26)
        entries.append(
            {
                "name": full_name,
                "short": fallback_name,
                "deleted": deleted,
                "start_cluster": start_clus,
                "size": size,
                "data": read_cluster_chain(start_clus, size, deleted) if start_clus >= 2 else b"",
            }
        )
    return entries


def solve():
    img = load_image()
    entries = parse_fat16_root(img)

    by_name = {e["name"].lower(): e for e in entries}
    cfg = json.loads(by_name["config.json"]["data"].decode("utf-8"))
    phq = cfg["plumber_hq"]
    xor_key = (phq["stolen_artifact"] + phq["origin_planet"]).encode("utf-8")

    target = by_name["tetrax_shard.dat"]
    assert target["deleted"], "Expected tetrax_shard.dat to be marked deleted"

    plaintext = bytes(b ^ xor_key[i % len(xor_key)] for i, b in enumerate(target["data"])).decode("utf-8")
    print(f"[+] Recovered deleted file: {target['name']} (cluster={target['start_cluster']}, size={target['size']})")
    print(f"[+] Derived XOR key: {xor_key.decode()}")
    print("\n--- DECRYPTED REPORT ---")
    print(plaintext)

    m = re.search(r"L3m0n\{[^}]+\}", plaintext)
    if m:
        print(f"[+] FLAG: {m.group(0)}")


if __name__ == "__main__":
    solve()
