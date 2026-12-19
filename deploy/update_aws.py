#!/usr/bin/python3
"""Install a reviewed release, keeping the store DB, media and credentials."""
import datetime as dt,hashlib,json,os,subprocess,sys,tarfile,time
from pathlib import Path
BASE=Path('/srv/willyam-store');CFG=Path('/etc/willyam-store')
def run(args,env=None,timeout=90):
    p=subprocess.run(args,capture_output=True,text=True,env=env,timeout=timeout)
    if p.returncode: raise RuntimeError(p.stderr[-2000:]+p.stdout[-1000:])
    return p.stdout+p.stderr
def main():
    if os.geteuid()!=0: raise RuntimeError('Requiere root')
    os.umask(0o022)
    archive=Path(sys.argv[1]);sha=sys.argv[2]
    with archive.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!=sha: raise RuntimeError('SHA256 no coincide')
    previous=(BASE/'current').resolve(strict=True)
    release=BASE/'releases'/('reviewed-'+sha[:12]);release.mkdir(mode=0o755)
    with tarfile.open(archive,'r:gz') as package:
        for m in package:
            if m.issym() or m.islnk() or not (release/m.name).resolve().is_relative_to(release): raise RuntimeError('Ruta de paquete inesperada')
        package.extractall(release,filter='data')
    for directory,dirs,files in os.walk(release):
        Path(directory).chmod(0o755)
        for name in files: (Path(directory)/name).chmod(0o644)
    if (release/'requirements.txt').read_bytes()!=(previous/'requirements.txt').read_bytes(): raise RuntimeError('Revisar cambio de dependencias antes de actualizar')
    values=dict(line.split('=',1) for line in (CFG/'store.env').read_text().splitlines() if line and not line.startswith('#'))
    env={**os.environ,**values,'PYTHONDONTWRITEBYTECODE':'1'}
    backup=CFG/'backups';backup.mkdir(mode=0o700,exist_ok=True)
    dump=backup/('before-'+sha[:12]+'.dump')
    with dump.open('wb') as stream:
        p=subprocess.run(['docker','exec','willyam-store-db','pg_dump','-U','postgres','-Fc','willyam_store'],stdout=stream,stderr=subprocess.PIPE,timeout=60)
    dump.chmod(0o600)
    if p.returncode: raise RuntimeError('No se obtuvo el respaldo previo')
    manage=[str(BASE/'venv/bin/python'),str(release/'manage.py')]
    run([*manage,'migrate','--noinput'],env=env)
    run([*manage,'seed_catalog'],env=env)
    run([*manage,'collectstatic','--noinput'],env=env)
    run([*manage,'check','--deploy','--fail-level','WARNING'],env=env)
    run(['docker','exec','willyam-store-db','psql','-U','postgres','-v','ON_ERROR_STOP=1','-c','ALTER ROLE willyam_app CREATEDB;'])
    try: test=run([*manage,'test','shop','--noinput'],env=env,timeout=180)
    finally: run(['docker','exec','willyam-store-db','psql','-U','postgres','-v','ON_ERROR_STOP=1','-c','ALTER ROLE willyam_app NOCREATEDB;'])
    (CFG/'test-output.txt').write_text(test);(CFG/'test-output.txt').chmod(0o600)
    unit=Path('/etc/systemd/system/willyam-store.service');nginx=Path('/etc/nginx/conf.d/willyam-store.conf')
    originals={unit:unit.read_text(),nginx:nginx.read_text()}
    try:
        unit.write_text(originals[unit].replace(str(previous),str(BASE/'current')))
        nginx.write_text(originals[nginx].replace(str(previous),str(BASE/'current')))
        run(['nginx','-t'])
        pending=BASE/'current.next';pending.symlink_to(release);os.replace(pending,BASE/'current')
        run(['systemctl','daemon-reload']);run(['systemctl','restart','willyam-store']);run(['systemctl','reload','nginx'])
        for _ in range(12):
            try:
                run(['curl','-fsS','--max-time','10','https://willyam.3.139.210.116.sslip.io/salud/']);break
            except RuntimeError: time.sleep(.5)
        else: raise RuntimeError('La nueva release no respondio')
    except Exception:
        for path,text in originals.items(): path.write_text(text)
        rollback=BASE/'current.rollback';rollback.symlink_to(previous);os.replace(rollback,BASE/'current')
        run(['systemctl','daemon-reload']);run(['systemctl','restart','willyam-store']);run(['systemctl','reload','nginx']);raise
    report=json.loads((CFG/'deployment.json').read_text());report.update(release=str(release),archive_sha256=sha,deployed_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    (CFG/'deployment.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'url':report['url'],'release':str(release),'tests':'passed','sha256':sha}))
if __name__=='__main__':main()
