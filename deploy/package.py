"""Create a reproducible source package without databases or credentials."""
import hashlib,json,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=ROOT/'build/willyam-store.tar.gz'
output.parent.mkdir(parents=True,exist_ok=True)
names=['config','shop','templates','static','catalog','deploy','docs','manage.py','requirements.txt','README.md']
files=[]
for name in names:
    p=ROOT/name
    if not p.exists(): continue
    files.extend(x for x in ([p] if p.is_file() else p.rglob('*')) if x.is_file() and '__pycache__' not in x.parts and x.suffix!='.pyc')
for p in files:
    if p.is_symlink() or not p.resolve().is_relative_to(ROOT): raise RuntimeError('Archivo inesperado')
    if p.name in ('.env','dev-secret') or p.suffix in ('.sqlite3','.ppk','.pem'): raise RuntimeError('Credencial o datos en el paquete')
with tarfile.open(output,'w:gz') as archive:
    for p in sorted(files): archive.add(p,arcname=p.relative_to(ROOT),recursive=False)
with output.open('rb') as stream: digest=hashlib.file_digest(stream,'sha256').hexdigest()
meta={'file':output.name,'sha256':digest,'bytes':output.stat().st_size,'files':len(files)}
(ROOT/'build/package.json').write_text(json.dumps(meta,indent=2)+'\n')
print(json.dumps(meta))
