"""Run only after reviewing all package sources. No TBO is executed here."""
from pathlib import Path
import hashlib,re
base=Path(__file__).resolve().parent
out=['MESTORE1'];pins=[];seen=set()
for row in (base/'apps.txt').read_text(encoding='utf-8-sig').splitlines():
    if not row.strip(): continue
    name,group,*desc=row.split('|')
    if not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,31}',name) or name.lower() in seen|{'mestore','settings','notes','security','aeda','setupwizard'}: raise ValueError(name)
    seen.add(name.lower())
    if len(desc)!=4 or group not in ('tools','game') or not all(desc) or any(ord(c)<32 for c in row): raise ValueError(row)
    raw=(base/'packages'/(name+'.tbo')).read_bytes()
    header=re.match(r'TBO1\r?\nid=([^\r\n]+)\r?\nversion=([0-9]+\.[0-9]+\.[0-9]+)\r?\nauthor=([^\r\n]+)\r?\n\r?\n',raw.decode('utf-8'))
    if not header or header[1]!=name or len(raw)>65536 or len(header[2])>20 or len(header[3].encode())>64 or b'\x00' in raw: raise ValueError(name)
    sha=hashlib.sha256(raw).hexdigest()
    record='|'.join([name,header[2],str(len(raw)),sha,group]+desc)
    if len(record.encode())>1024: raise ValueError(name)
    out.append(record);pins.append(' '.join((name,header[2],sha)))
catalog=('\n'.join(out)+'\n').encode()
if len(catalog)>49152 or len(seen)>80: raise ValueError('Catalog limit exceeded')
(base/'catalog.txt').write_bytes(catalog)
(base/'MeStore.approved').write_bytes(('\n'.join(pins)+'\n').encode())
print('Packages:',len(seen),'Copy MeStore.approved to /TabletOS/ on trusted devices.')
