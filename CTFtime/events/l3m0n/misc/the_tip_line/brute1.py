
import itertools, sys
sys.path.insert(0,'.')
import unseal

blob=open('tip_line_06-1147.sealed','rb').read()
seals=[
 'L3m0n{34ed8ffb576461f4758511b909556c9c}',
 'L3m0n{sm1l3_f0r_th3_c4m3r4}',
 'EX-14','EX14','exhibit 14','EXHIBIT 14','14',
 '06-1147','CASE 06-1147','11/05/2006',
 'EX-14 11/05/2006','CASE 06-1147 EX-14',
 'CBI FORENSIC IMAGING UNIT','EVIDENCE SEAL',
 'CASE 06-1147 / EX-14 / north wall, living room',
]
names=[
 'LANTERN MOTH','ASK FOR "LANTERN MOTH"','ASK FOR LANTERN MOTH',
 'MOTH','LANTERN MOTH"','"LANTERN MOTH',
]
for s,n in itertools.product(seals,names):
    try:
        c=unseal.open_contents(blob,s,n)
        print('HIT seal=%r name=%r len=%d' % (s,n,len(c)))
        open('released.zip','wb').write(c)
        break
    except unseal.ReleaseRefused:
        pass
else:
    print('no hit')
