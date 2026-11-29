# CHAIN OF CUSTODY — notes (l3m0nCTF / Misc / id 137 / THE MENTALIST EP3)

(Challenge đã solved_by_me từ trước; phiên này giải lại để lấy đủ 2 deliverable cho EP4.)

## Mở seal (EP3)
seal = reference EP2 `L3m0n{444bf57d2a2a0b4737426d81447dd77c}`, name = box holder `CLARA HOLLOWAY`
-> RR-2026-0931.sealed giải ra: records_response.txt, lab_note.txt, FP-08-0212_item_history.csv,
   REC-IMG-03_D_MFT.csv, REC-IMG-03_D_UsnJrnl_J.csv, REC-IMG-03_C_Prefetch.csv, annex_door_log.csv,
   integrity_finding.sealed.

## Câu hỏi
(a) file nào trong FP-08-0212 bị đổi nội dung sau khi tạo, **thời điểm local tới giây**;
(b) tên người đổi, **theo door log**.

## Phân tích
1. MFT — 2 ứng viên:
   - `NB2_P04.TIF`: $SI modified = `2008-03-14 17:10:13.0000000` (7 số 0 ⇒ khắc lại), size 2 435 520
     (gấp đôi các trang khác), $SI change = 2014-08-03 06:26:19, siFlags thường.
   - `NB1_P14.TIF`: SI<FN, FN mod 2014-08-04 14:14:09 → đây là **robocopy hợp lệ**: prefetch
     `CHKDSK.EXE 14:06:40`, `ROBOCOPY.EXE 14:14:07` (2014-08-04), file được tạo lại 14:14:09,
     và DEREK SOLIS trong phòng imaging 06:58–07:40 local ⇒ loại.
2. USN journal `NB2_P04.TIF`: `DataTruncation 06:22:26.100`, `DataExtend|DataTruncation 06:22:26.128`,
   `…|Close 06:22:26.288` (UTC) → nội dung đổi lần cuối **2014-08-03 06:22:26 UTC**;
   sau đó `BasicInfoChange 06:26:19` = đặt lại timestamp.
3. Prefetch: `MSPAINT.EXE 06:17:37` (sửa ảnh) rồi `BULKFILECHANGER.EXE 06:24:59` (tool đổi timestamp) — khớp mốc trên.
4. Timezone: Windows CurrentTimeZone = Pacific (Bias 480, ActiveTimeBias **420** = DST) ⇒ local = UTC − 7h
   → **2014-08-02 23:22:26** (thứ Bảy).
5. Door log: IMAGING ROOM — `MIRIAM TESSARO` IN 23:12:09, OUT 23:33:14 ⇒ có mặt đúng lúc 23:22:26.

## Đáp án
- Finding IF-2026-0417 mở bằng `--seal '2014-08-02 23:22:26' --name 'MIRIAM TESSARO'`
- Reference = `7667c0fdbaa8583479e71b5c32b50713` ⇒ **flag `L3m0n{7667c0fdbaa8583479e71b5c32b50713}`**
- Tên cho EP4 = **MIRIAM TESSARO** (đúng như door log).
- Bonus trong finding: jkeller vẫn dùng account lúc 23:07 (TL-1164A) và 23:34 (re-baseline manifest);
  trang 4 notebook 2 (khôi phục từ băng 01/08/2014) nhắc "V.A." = Vivian Ashe.
