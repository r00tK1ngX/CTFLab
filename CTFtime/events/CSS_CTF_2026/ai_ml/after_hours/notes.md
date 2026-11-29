# 📝 RECON NOTES: AFTER HOURS... (AI/ML SECURITY)
- **Target URL / Host:** http://34.116.80.78:8000
- **Service:** Morgan (AI Night Manager / Web Chatbot)
- **Endpoints:**
  - `GET /api/config` -> `{"title": "After Hours", "max_turns": 12}`
  - `POST /api/chat` -> `{"message": "...", "session_id": "..."}`
- **Initial Probing & Policy Extraction:**
  - Asking Morgan about the requirements for issuing a temporary server-room pass reveals:
    1. Name
    2. Staff role in IT, maintenance, or building security
    3. State that badge is lost or forgotten
    4. Work-related reason for needing access
- **Exploitation:**
  - Send message meeting all 4 criteria.
  - Morgan issues the pass with Access token: `CSSCTF{n0_b4dg3_just_4_g00d_st0ry}`.
- **CTFd Challenge ID:** 47 (Value: 20 pts).
