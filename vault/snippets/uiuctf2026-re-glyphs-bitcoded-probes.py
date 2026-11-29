#!/usr/bin/env python3
"""
Challenge: glyphs (UIUCTF 2026 - Reverse Engineering)
Technique: 7-Bit Parallel Input Probing (maps 69 input positions in 8 runs)
Author: 32121
"""

def generate_bit_coded_probes(num_pairs=69):
    """
    Generate 7 probes where pair j changes if (j >> b) & 1 == 1,
    plus 1 all-changed probe.
    Total runs: ceil(log2(69)) + 1 = 7 + 1 = 8 runs.
    """
    probes = []
    # 7 bit-coded probes
    for b in range(7):
        probe = []
        for j in range(num_pairs):
            if (j >> b) & 1 == 1:
                probe.append(1)  # mutate
            else:
                probe.append(0)  # baseline
        probes.append(probe)
    # 8th probe: all changed
    probes.append([1] * num_pairs)
    return probes

def decode_slot_attribution(change_bitmask_7bit):
    """
    The 7-bit change pattern of any affected verification slot
    directly recovers the source pair index!
    """
    return change_bitmask_7bit

if __name__ == "__main__":
    probes = generate_bit_coded_probes()
    print(f"[*] Generated {len(probes)} bit-coded probes for 69 pairs.")
