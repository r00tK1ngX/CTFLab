#!/usr/bin/env python3
"""KILL CHAIN (L3m0nCTF 2026, misc) - reproducible solver.

Usage: python3 solve.py <capture.pcap> [checkpoint_url]

Chain: DNS base32 (FRAG1 + STEGKEY) -> steghide on badge.jpg (FRAG2)
       -> appended ZIP in JPEG -> ./agent <FRAG2> (FRAG3) -> POST /assemble -> flag
"""
import sys, os, re, io, zipfile, base64, subprocess, tempfile

DOMAIN = b'.l3m0n-corp.net'

def dns_stream(pcap_path: str) -> bytes:
    """Decode the base32 labels of the DNS queries (EXFIL) in wire order."""
    names = subprocess.run(['tshark', '-r', pcap_path, '-Y', 'dns.flags.response==0',
                            '-T', 'fields', '-e', 'dns.qry.name'],
                           check=True, capture_output=True, text=True).stdout.split()
    out = []
    for name in names:
        label = name.split('.')[0]
        if not re.fullmatch(r'[A-Z2-7]{8,}', label):
            continue
        pad = label + '=' * ((8 - len(label) % 8) % 8)
        try:
            out.append(base64.b32decode(pad))
        except Exception:
            pass
    return b''.join(out)


def carve_jpeg(pcap_path: str, work: str) -> bytes:
    """Export the HTTP object (tshark) and return the JPEG bytes up to the appended ZIP."""
    subprocess.run(['tshark', '-r', pcap_path, '--export-objects', f'http,{work}', '-q'],
                   check=True, capture_output=True)
    jpg = [f for f in os.listdir(work) if f.lower().endswith(('.jpg', '.jpeg'))][0]
    return open(os.path.join(work, jpg), 'rb').read()

def main():
    pcap_path = sys.argv[1]
    inst = sys.argv[2] if len(sys.argv) > 2 else None
    work = tempfile.mkdtemp(prefix='killchain_')

    # stage 1 - DNS exfil
    stream = dns_stream(pcap_path)
    print('[*] DNS stream:', stream.decode(errors='replace'))
    body = stream.split(b'L3m0n{')[0]          # everything before the decoy flag
    fields = dict(re.findall(rb'([A-Z0-9]+)=([^;\s]+)', body))
    frag1 = fields[b'FRAG1'].decode()
    stegkey = fields[b'STEGKEY'].decode()
    print('[+] FRAG1 =', frag1, '| STEGKEY =', stegkey)

    # stage 2 - steghide on the badge
    jpg = os.path.join(work, 'badge.jpg')
    obj = carve_jpeg(pcap_path, work)            # raw HTTP object (JPEG + appended ZIP)
    zoff = obj.find(b'PK\x03\x04')
    open(jpg, 'wb').write(obj[:zoff])
    subprocess.run(['steghide', 'extract', '-sf', jpg, '-p', stegkey, '-f'],
                   cwd=work, check=True, capture_output=True)
    note = open(os.path.join(work, 'stage2_payload.txt'), 'rb').read()
    frag2 = re.search(rb'FRAG2=([0-9a-f]+)', note).group(1).decode()
    print('[+] FRAG2 =', frag2)

    # stage 3 - appended ZIP -> agent binary -> FRAG3
    eocd = obj.rfind(b'PK\x05\x06')
    z = zipfile.ZipFile(io.BytesIO(obj[zoff:eocd + 22]))
    agent = os.path.join(work, 'agent')
    open(agent, 'wb').write(z.read('agent'))
    os.chmod(agent, 0o755)
    out = subprocess.run([agent, frag2], capture_output=True, text=True).stdout.strip()
    print('[*] agent:', out)
    frag3 = re.search(r'FRAG3=([0-9a-f]+)', out).group(1)
    print('[+] FRAG3 =', frag3)

    # stage 4 - live checkpoint
    if inst:
        r = subprocess.run(['curl', '-s', inst.rstrip('/') + '/assemble',
                            '-d', f'part1={frag1}', '-d', f'part2={frag2}', '-d', f'part3={frag3}'],
                           capture_output=True, text=True).stdout
        print('[+] checkpoint:', r)
    print('[i] workspace:', work)

if __name__ == '__main__':
    main()
