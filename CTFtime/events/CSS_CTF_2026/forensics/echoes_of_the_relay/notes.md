# 📝 RECON NOTES: echoes_of_the_relay (FORENSICS)
- **Target File:** relay_backup.img (32MB ext4 filesystem)
- **Challenge ID:** 1 (33 points, Beginner Forensics)
- **Key Artifacts:** 
  - Deleted inode 25: `emergency_note.txt` (password: `severance2101`)
  - Inode 24: `relay_status.png` with appended ZIP archive at offset 19274
- **Captured Flag:** CSSCTF{d3l3t3d_d03snt_m34n_g0n3}
