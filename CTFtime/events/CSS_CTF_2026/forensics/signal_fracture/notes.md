# 📝 RECON NOTES: signal_fracture (DIGITAL FORENSICS)
- **Target Files:** `src/KBR17_relay.img`, `src/KBR17_uplink.pcap`
- **Category:** Forensics
- **Platform:** CSS CTF Semester 2 2026: Return of Nexus (Challenge ID: 19)
- **Points:** 249 (Intermediate)
- **Description:**
  > "KBR-17 came back online for only fourteen seconds before the Nexus fabric collapsed again. A passive tap captured the relay's final uplink, and technicians recovered the relay drive exactly as it was after emergency shutdown.
  > Two details survived in the maintenance notes: the scheduler catalog was intact even though the spool index had been purged and uplink retries may have produced more than one copy of the same fragment.
  > Flag Format: CSSCTF{...}"
- **Triage & Analysis:**
  1. `KBR17_relay.img` is a 64MB disk image with two partitions:
     - Partition 1 (Linux ext4, start sector 2048): Contains `/home/operator/maintenance.txt`, `/opt/nexus/docs/fragment-format.txt`, `/var/log/nexus/transfer.log`, `/var/lib/nexus/scheduler/relay.db`, and objects cache `/var/cache/nexus/objects/`.
     - Partition 2 (Non-FS Data 0xda, start sector 53248): Raw ring buffer spool for uncommitted and purged fragments.
  2. Protocol Specification (`fragment-format.txt`):
     - Magic: `NXFR` (4 bytes)
     - Session ID: uint32 BE (emergency burst session `0x6E2C17A9`)
     - Sequence: uint16 BE (0 to 7)
     - Total Fragments: uint16 BE (8)
     - Payload Length: uint32 BE
     - Payload CRC32: uint32 BE
     - Payload data (hashed via SHA-256 in scheduler database)
  3. Catalog Reconciliation (`relay.db`):
     - Session `6E2C17A9` expected 8 fragments.
     - Seq 1 & 4 were resident in cache (`/var/cache/nexus/objects/`).
     - Seq 3, 6, 7 were captured in `KBR17_uplink.pcap` (with a bad retry duplicate on seq 6 filtered via SHA-256).
     - Seq 0, 2, 5 were carved from the unallocated raw spool ring in Partition 2.
  4. Reconstruction:
     - Concatenating fragments 0..7 yielded a 6725-byte gzip compressed tar archive (`emergency_burst_17.tar.gz`).
     - Extracted `final_message.txt` contains the authorization token flag.
- **Flag Captured:** `CSSCTF{fragment_t3ll_th3_st0ry}` (Status: Correct / Verified on platform)
