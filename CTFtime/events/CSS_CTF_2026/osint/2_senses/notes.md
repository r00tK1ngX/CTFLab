# 📝 RECON NOTES: 2(-1) SENSES (OSINT)
- **Target File:** `2senses_puzzle.wav` (RIFF WAVE audio, 44100 Hz mono).
- **Metadata Analysis:**
  - `exiftool` reveals:
    - Artist: `CSSCTF{WHOS_THIS_FLUFFMASTER_MR...`
    - Comment: `}`
- **Spectrogram Investigation:**
  - Running ffmpeg `showspectrumpic` renders a spectrogram containing:
    1. Text: `Chinaski` (TitleCase: capital C, lowercase hinaski).
    2. Image/Silhouette: Profile of a cat on the right.
- **OSINT Attribution:**
  - Title `2(-1) Senses` hints at **VS** (Venetian Snares) / "2 senses minus 1 = visual hidden in audio".
  - Venetian Snares (Aaron Funk)'s 2001 breakthrough album is titled *Songs About My Cats*.
  - Track 1 is titled *Chinaski*, named after his cat Mr. Chinaski (tribute to Charles Bukowski's alter ego Henry Chinaski).
  - Track 14 *Look* is famously embedded with spectrogram imagery of his cats.
  - Track 7 is titled *Fluff Master*.
- **Flag Synthesis:**
  - Format: `CSSCTF{WHOS_THIS_FLUFFMASTER_MR_Chinaski}`.
  - CTFd Submission Status: Correct (+30 points).
