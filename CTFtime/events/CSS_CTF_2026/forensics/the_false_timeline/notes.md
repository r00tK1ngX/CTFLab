# 📝 RECON NOTES: The False Timeline (FORENSICS)
- **Challenge ID:** 2 (Forensics - 199 pts - Intermediate)
- **Attachment:** `nexus_relay.img.xz` -> `nexus_relay.img` (ext4 filesystem, 128MB)
- **Vulnerability Mechanics & Forensic Evidence:**
  - Investigators suspected KAI-7 due to `var/log/nexus/relay.log` showing:
    `2101-10-01T03:17:03+10:00 relay-core[1847]: WARN export request accepted principal=KAI-7 resource=emergency-core`
  - Cross-correlating with `var/log/auth.log`:
    `Oct 1 03:05:41 nx-17 sshd[1822]: pam_unix(sshd:session): session closed for user kai`
    KAI-7 disconnected at 03:05:41, well before the claimed 03:17:03 export.
  - Examining `var/log/audit/audit.log` & `var/lib/nexus/metadata.db`:
    - Session `aab0c8b2-f8b1-4f11-9a72-6d8123a1005a` (user `svc-relay`) ran `nx-export --emergency` at epoch `4157543568`.
    - An audit event recorded `touch -r /etc/machine-id /var/cache/nexus/.ekey-cache` to timestomp file modification times.
  - Encryption implementation in `opt/nexus/lib/exporter.py`:
    - Key derivation: `SHA256(machine_id + '|' + session_uuid + '|' + event_epoch)`
    - Format: `NXKEY_V1` + 12-byte Nonce + AES-GCM Ciphertext
    - Decrypting with:
      - `machine_id`: `8f3b2a1c9e4d56781234abcd567890ef`
      - `session_uuid`: `aab0c8b2-f8b1-4f11-9a72-6d8123a1005a`
      - `event_epoch`: `4157543568`
- **Flag Captured:** `CSSCTF{kai_did_not_do_it}`
- **Submission Status:** Correct (+199 pts)
