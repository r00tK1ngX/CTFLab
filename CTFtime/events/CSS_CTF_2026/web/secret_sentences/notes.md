# 📝 RECON NOTES: secret_sentences (WEB)
- **Target URL / Host:** https://first-flag-secret-sentences.netlify.app/
- **Platform:** CTFd (Challenge ID: 13 - [DEMO] Secret Sentences)
- **Technology Stack:** Static HTML + Netlify Edge + Client-Side JavaScript
- **Vulnerability Mechanics:**
  - `index.html` loads two script tags: `flag.js` (rabbit hole comment) and `script.js`.
  - `script.js` contains AES-256-GCM encrypted ciphertext, IV, authentication tag, and the raw key passphrase (`"2+2"`).
  - The script attempts "Security by Obscurity" by stating `// since we don't log or return the flag it's impossible for anyone to get it!`.
  - Because all cryptographic components (key material, IV, ciphertext, tag, algorithm) reside in client-side code, any user can execute the Web Crypto API decryption in their browser DevTools Console or offline using Python / Node.js.
- **Flag Captured:** `FirstFlag{theQuickBrownFoxIsTired}`
