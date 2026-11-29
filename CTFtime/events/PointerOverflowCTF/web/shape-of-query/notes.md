# 🎯 CHALLENGE RECON: THE SHAPE OF QUERY

- **Event:** Pointer Overflow CTF 2026 (UW-Stevens Point)
- **Challenge URL:** https://pointeroverflowctf.com/challenges/shape-of-query/
- **Portal URL:** https://shape-of-query.pointeroverflowctf.com
- **Category:** Web Exploitation (WEB 300)
- **Target Status:** [SOLVED & SUBMITTED]
- **Operator:** r00tK1ngX_VN (Team: DTU_CTF)

---

## 🔍 1. Challenge Overview & Description
Progress relies on having the right infrastructure to foster collaboration. A frictionless system for the exchange of ideas, integrity-preserving measures, and plenty of backup. Head over to my Collaborative Research Portal and poke around a little. I am most concerned about user security. Last thing we need is for researchers to start meddling with each others' stuff.

- **Session Token Mint:** `SHAPE1.326.81.HM4L7IC5Y5WVAZES.1790521171.BEDCVEJE3PLG2N2WOTMKHCXSRR`
- **Exchange Endpoint:** `POST /session/exchange` with `{"token": token}`.

---

## 🔬 2. Root Cause Analysis (RCA)
- **Attack Vector:** GraphQL Broken Object-Level Authorization (BOLA) via Nested Graph Traversal.
- **Vulnerability Breakdown:**
  1. Direct query `Query.user(id: "admin_326")` is restricted with access control ("You may only view yourself" -> returns `null`).
  2. However, the schema allows traversing relationships through `Query.me -> team -> members`.
  3. The resolver for `User.privateNotes` on the nested `Team.members` list lacks field-level authorization checks.
  4. Querying the nested relation:
     ```graphql
     query {
       me {
         team {
           members {
             username
             role
             privateNotes
           }
         }
       }
     }
     ```
     allows leaking the private notes of the team admin (`admin_326`).

---

## 🛠️ 3. Solved & Loot
- **Flag:** `POCTF{81.326.HM4L7IC5Y5WVAZES.RX2KAXEHIDX4ZBH5HTAXEIF6SM}`
- **Submission Result:** `{"correct": true, "message": "Correct."}`
