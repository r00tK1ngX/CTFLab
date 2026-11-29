# 📝 RECON NOTES: ChromaStone (FORENSICS) — L3m0nCTF 2026
- **Challenge:** ChromaStone (Forensics)
- **Event:** `l3m0n` (`https://play.l3m0nctf.xyz/`)
- **Workspace:** `/home/r00tK1ngX/CTFLab/CTFtime/events/l3m0n/forensics/ChromaStone/`
- **Flag Format:** `L3m0n{...}`
- **Status:** SOLVED (`L3m0n{1f8abb7f1a399867dbafb7750bfd787a}`)

---

## 📋 Description (The task)
> An intergalactic crisis has erupted following the theft of the sacred Chromastone crystal from the core vaults ofPetropia. Plumber command deployed four investigative units to track the perpetrators and secure the coordinates of the missing crystal.
>
> However, high-level sabotage compromised field communications before the traitor could be apprehended, leavingthe central archive offline. We have recovered a raw emergency snapshot of the Plumber Omnitrix backup system. As our lead forensic analyst, your mission is to investigate the backup, piece together what happened, and recover the classified crystal intelligence.

---

## 🔍 Artifacts & Forensic Findings
1. **Archive:** `src/omnitrix_backup.zip` (`40,018` B, SHA-256 `1b4c7d626306aae0f893587059b34209919fd1008694869d4a274843112871d6`)
2. **Disk Image:** `src/omnitrix_backup.img` (`33,554,432` B = 32 MiB, FAT16 volume `PLUMBER01`, 512 B/sector, 4 sectors/cluster = 2048 B/cluster, Data Area starts at sector 132, Cluster Area at sector 164).
3. **Active Files Analyzed:**
   - `app.log` (inode 63, `6,677` B): Ghi lại toàn bộ sự kiện phá hoại bởi traitor **Kevin 11** (`Group 3`). Kevin 11 xóa toàn bộ 11 file của Group 3 bằng xóa FAT chuẩn — chỉ đánh dấu directory entry (`0xE5`), dữ liệu cluster không bị ghi đè. Nhấn mạnh mục tiêu ưu tiên: `tetrax_shard.dat`.
   - `config.json` (inode 65, `1,333` B): Khai báo thuật toán `XOR-stream` cho riêng `tetrax_shard.dat` với key derivation `concat(stolen_artifact, origin_planet)` (no separator, no hashing) = `"Chromastone-CrystalPetropia"`.
4. **Deleted Target Recovery:**
   - `tetrax_shard.dat` (inode 44, short name `_ETRAX~1.DAT`, size `1,280` B, sectors `244 245 246` — cluster 22).
   - Phục hồi trực tiếp via `icat omnitrix_backup.img 44` hoặc đọc cluster 22 (`< 2048` B, nằm gọn trong 1 cluster).
   - Giải mã XOR tuần hoàn với key `Chromastone-CrystalPetropia` -> thu được bản báo cáo tình báo của Tetrax Shard và flag `L3m0n{1f8abb7f1a399867dbafb7750bfd787a}`.
