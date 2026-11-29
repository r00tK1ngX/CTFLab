# solfire — notes tác chiến

## Instance (CyLab Security Academy)
- Challenge id: **302** | event picoCTF 2022 (id 70) | category Binary Exploitation (id 6) | tags: blockchain
- Instance `on_demand`, sống ~10 phút; **port thay đổi mỗi lần start** → luôn đọc lại description:
  `python3 ~/CTFLab/tools/cylab.py instance 302 --start --wait 8`
- Artifact: `solfire.tar.gz` = `solfire/{src/main.rs, solfire.so, Cargo.toml, Cargo.lock, Dockerfile}`
- Flag **theo instance**: `academy{c9d4c62a}` (harness đọc `FLAG` từ env container)

## Sự thật quan trọng
- `program_pubkey` (solfire) **deterministic**: `Keypair::generate(StdRng(sha256(solfire.so)))`
  → luôn `FfokbmLpU4Wcp5PMf4aJnATSruVKruf9PxJhtRaMLkRv`; vault PDA = `GJ3N8V6A1GyyJBXR13MFdSv55nQ6UmuhaE5HbBXwdWAC` (bump 253, = PDA(["vault"], program)).
- Runtime = **solana-program-test 1.8.11** + poc-framework 0.1.4; `fee_rate_governor.lamports_per_signature = 0` ⇒ **không mất phí**, 10 lamports là đủ.
- Harness **không in log/không panic** khi tx fail ⇒ thất bại chỉ thấy "số dư không đổi" ⇒ debug mù.

## Địa chỉ/giá trị chốt
| thứ | giá trị |
|---|---|
| WithdrawInput | `[u32 opcode=2][u32 balance_index][u32 lamports][u8 vault_bump]` (gửi 16 byte) |
| balance_index | **640** (0x280) — check `>= 641` mới panic |
| lamports | **50000** (phải ≤ deposits đọc ra = 65919 = 0x101FF) |
| CreateAccount (system) | `[u32 tag=0][u64 lamports=1][u64 space=0][owner 32B]` = 52 byte |
| withdraw accounts | `[clock, system, balances(owner=solfire), recipient(user, PHẢI signer), funder=vault]` |
| hệ quả OOB | `data+10240 = rent_epoch (withdraws)`, `data+10248 = header account KẾ TIẾP (deposits)` |

## Toolchain (bắt buộc đúng thời)
- bpf-tools **v1.23** (llvm 13 + rustc 1.56-dev): `https://github.com/solana-labs/bpf-tools/releases/download/v1.23/solana-bpf-tools-linux.tar.bz2` → `~/.solana-bpf-tools`
- bpf-sdk 1.9.13 (C headers + bpf.ld): `solana-labs/solana` release v1.9.13 asset `bpf-sdk.tar.bz2` → `/tmp/bpf-sdk`
- Build: `solve/build.sh solve.c solve` (clang `-target bpf -march=bpfel+solana`, `ld.lld --entry entrypoint`, `llvm-objcopy --strip-all`)

## Harness local (để có log)
- `harness_local/` = Dockerfile + src (đã patch `main.rs` in `exec_result.transaction.meta`)
- Build trực tiếp trên host: rustup toolchain **1.59.0** + `libudev-dev` + `cargo build --release` (~2m30s)
- Chạy: `./local_test.sh [path/to.so]` → harness ở 127.0.0.1:8080 + log runtime ở `/tmp/solfire_harness.log`
- Docker base image bullseye (2022) **apt 404** ⇒ đừng build trong Docker, build trên host.

## Dead-end / cảnh báo (đã tốn thời gian)
1. `invoke_signed` truyền seeds **thiếu bump** ⇒ `Could not create program address with signer seeds:
   Provided seeds do not result in a valid address` (im lặng trên remote). Seeds đúng: 1 seed `"A"+bump` (2 byte).
2. **Không dùng `static`** trong program SBF ⇒ sinh `.bss` ⇒ loader từ chối ⇒ EOF ngay sau khi gửi .so.
3. Deposit khống để lấy `deposits`: bất khả thi (cần ~5000 vòng CPI > 200.000 CU).
4. Fake program/pubkey để trùng owner: không CPI được vào BPF loader on-chain.
5. `readelf -h`, `checksec` không dùng được cho `.so` BPF; dùng `llvm-readelf`/`llvm-objdump` (bản trong bpf-tools).
