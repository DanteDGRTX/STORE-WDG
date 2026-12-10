#!/usr/bin/python3
"""Deploy an isolated store on the owner's existing EC2, never touch DispenSalud."""
import datetime as dt,hashlib,json,os,pwd,secrets,shutil,subprocess,sys,time
from pathlib import Path
HOST='willyam.3.139.210.116.sslip.io'
BASE=Path('/srv/willyam-store')
CFG=Path('/etc/willyam-store')
USER='willyam-store'
def run(args,timeout=120,env=None,input=None):
    r=subprocess.run(args,capture_output=True,text=True,timeout=timeout,env=env,input=input)
    if r.returncode: raise RuntimeError(f'{args[0]} fallo: {r.stderr[-2000:]} {r.stdout[-1000:]}')
    return r.stdout
def private(path,text,mode=0o600):
    if path.is_symlink(): raise RuntimeError('No se escribe mediante enlaces')
    path.write_text(text); path.chmod(mode)
def main():
    if os.geteuid()!=0: raise SystemExit('Requiere root')
    os.umask(0o022)
    archive=Path(sys.argv[1]).resolve()
    expected=sys.argv[2]
    with archive.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!=expected: raise RuntimeError('El paquete cambio')
    if BASE.exists() or CFG.exists(): raise RuntimeError('La tienda ya existe; no se sobrescribe automaticamente')
    BASE.mkdir(mode=0o755); CFG.mkdir(mode=0o700)
    try: pwd.getpwnam(USER)
    except KeyError: run(['useradd','--system','--home-dir',str(BASE),'--shell','/usr/sbin/nologin',USER])
    release=BASE/'releases'/'initial';release.mkdir(parents=True,mode=0o755)
    run(['tar','-xzf',str(archive),'-C',str(release)])
    for directory,dirs,files in os.walk(release):
        Path(directory).chmod(0o755)
        for name in files: (Path(directory)/name).chmod(0o644)
    data=BASE/'data'; data.mkdir(mode=0o700); shutil.chown(data,user=USER,group=USER)
    media=BASE/'media';media.mkdir(mode=0o755);shutil.chown(media,user=USER,group=USER)
    (BASE/'current').symlink_to(release)
    root_password=secrets.token_urlsafe(40);app_password=secrets.token_urlsafe(40);secret=secrets.token_urlsafe(64)
    private(CFG/'postgres.env',f'POSTGRES_DB=willyam_store\nPOSTGRES_USER=postgres\nPOSTGRES_PASSWORD={root_password}\nPOSTGRES_INITDB_ARGS=--data-checksums\n')
    run(['docker','pull','postgres:16'],timeout=180)
    run(['docker','volume','create','willyam_store_postgres'])
    run(['docker','run','-d','--name','willyam-store-db','--restart','unless-stopped','--memory','512m','--cpus','1',
         '--env-file',str(CFG/'postgres.env'),'-p','127.0.0.1:5544:5432','-v','willyam_store_postgres:/var/lib/postgresql/data',
         '--log-opt','max-size=10m','--log-opt','max-file=3','postgres:16'])
    for _ in range(30):
        if subprocess.run(['docker','exec','willyam-store-db','pg_isready','-U','postgres'],capture_output=True).returncode==0: break
        time.sleep(1)
    else: raise RuntimeError('PostgreSQL no esta listo')
    sql=f"CREATE ROLE willyam_app LOGIN PASSWORD '{app_password}' NOSUPERUSER NOCREATEDB NOCREATEROLE;\nALTER DATABASE willyam_store OWNER TO willyam_app;\n"
    run(['docker','exec','-i','willyam-store-db','psql','-U','postgres','-v','ON_ERROR_STOP=1'],input=sql)
    values={'STORE_DEBUG':'0','STORE_SECRET_KEY':secret,'STORE_ALLOWED_HOSTS':HOST,'STORE_CSRF_ORIGINS':'https://'+HOST,
        'STORE_DOMAIN':'zapatillaswillyamstorel.com','STORE_DATA_DIR':str(data),'STORE_MEDIA_DIR':str(media),'STORE_DB_NAME':'willyam_store',
        'STORE_DB_USER':'willyam_app','STORE_DB_PASSWORD':app_password,'STORE_DB_HOST':'127.0.0.1','STORE_DB_PORT':'5544'}
    private(CFG/'store.env',''.join(f'{k}={v}\n' for k,v in values.items()))
    env={**os.environ,**values,'PYTHONDONTWRITEBYTECODE':'1'}
    venv=BASE/'venv';run(['/usr/bin/python3','-m','venv',str(venv)])
    python=str(venv/'bin/python')
    run([python,'-m','pip','install','-r',str(release/'requirements.txt')],timeout=240)
    manage=[python,str(release/'manage.py')]
    run([*manage,'migrate','--noinput'],env=env)
    run([*manage,'seed_catalog'],env=env)
    run([*manage,'collectstatic','--noinput'],env=env)
    run([*manage,'check','--deploy','--fail-level','WARNING'],env=env)
    run([*manage,'bootstrap_admin','--email','dant3dg@gmail.com','--output','/root/willyam-store-admin.json'],env=env)
    # Production tests run in a separate DB; no fixtures enter the published database.
    run(['docker','exec','willyam-store-db','psql','-U','postgres','-v','ON_ERROR_STOP=1','-c','ALTER ROLE willyam_app CREATEDB;'])
    try:
        test_output=run([*manage,'test','shop','--noinput'],env=env,timeout=180)
        private(CFG/'test-output.txt',test_output)
    finally: run(['docker','exec','willyam-store-db','psql','-U','postgres','-v','ON_ERROR_STOP=1','-c','ALTER ROLE willyam_app NOCREATEDB;'])
    unit=f'''[Unit]\nDescription=Zapatillas Willyam Store\nAfter=network.target docker.service\nRequires=docker.service\n[Service]\nUser={USER}\nGroup={USER}\nWorkingDirectory={release}\nEnvironmentFile={CFG}/store.env\nEnvironment=PYTHONDONTWRITEBYTECODE=1\nExecStart={venv}/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8011 --workers 2 --timeout 45 --max-requests 600 --max-requests-jitter 80 --access-logfile - --error-logfile -\nRestart=on-failure\nRestartSec=4\nUMask=0077\nNoNewPrivileges=true\nPrivateTmp=true\nProtectHome=true\nProtectSystem=strict\nReadWritePaths={data} {media}\nProtectKernelTunables=true\nProtectKernelModules=true\nProtectControlGroups=true\nRestrictSUIDSGID=true\nRestrictAddressFamilies=AF_UNIX AF_INET AF_INET6\nMemoryMax=900M\nTasksMax=100\n[Install]\nWantedBy=multi-user.target\n'''
    private(Path('/etc/systemd/system/willyam-store.service'),unit,0o644)
    acme=BASE/'acme';acme.mkdir(mode=0o755)
    http=f'''server {{\n listen 80;\n server_name {HOST};\n location /.well-known/acme-challenge/ {{ root {acme}; }}\n location / {{ return 503 "Willyam Store: preparando HTTPS.\\n"; }}\n}}\n'''
    nginx=Path('/etc/nginx/conf.d/willyam-store.conf');private(nginx,http,0o644)
    run(['nginx','-t']);run(['systemctl','reload','nginx'])
    run(['certbot','certonly','--webroot','-w',str(acme),'-d',HOST,'--cert-name','willyam-store-preview','--non-interactive','--agree-tos','--register-unsafely-without-email'],timeout=180)
    nginx_text=f'''server {{\n listen 80;\n server_name {HOST};\n location /.well-known/acme-challenge/ {{ root {acme}; }}\n location / {{ return 301 https://$host$request_uri; }}\n}}\nserver {{\n listen 443 ssl;\n server_name {HOST};\n ssl_certificate /etc/letsencrypt/live/willyam-store-preview/fullchain.pem;\n ssl_certificate_key /etc/letsencrypt/live/willyam-store-preview/privkey.pem;\n ssl_protocols TLSv1.2 TLSv1.3;\n client_max_body_size 6m;\n location /static/ {{ alias {release}/staticfiles/; add_header X-Content-Type-Options nosniff always; expires 30d; }}\n location /media/ {{ alias {media}/; add_header X-Content-Type-Options nosniff always; }}\n location / {{ proxy_pass http://127.0.0.1:8011; proxy_set_header Host $host; proxy_set_header X-Real-IP $remote_addr; proxy_set_header X-Forwarded-Proto $scheme; proxy_set_header X-Forwarded-For $remote_addr; proxy_read_timeout 50s; }}\n}}\n'''
    private(nginx,nginx_text,0o644);run(['nginx','-t'])
    run(['systemctl','daemon-reload']);run(['systemctl','enable','--now','willyam-store'])
    run(['systemctl','reload','nginx'])
    run(['curl','-fsS','--max-time','20','https://'+HOST+'/salud/'])
    # The retired project's workloads must remain stopped.
    for old in ['dispensalud-web','dispensalud-portal','dispensalud-supervision']:
        if subprocess.run(['systemctl','is-active','--quiet',old]).returncode==0: raise RuntimeError('Se detecto un servicio antiguo activo')
    report={'url':'https://'+HOST,'domain_pending':'zapatillaswillyamstorel.com','payments':'simulated','database':'PostgreSQL16',
            'service':'willyam-store','release':str(release),'deployed_utc':dt.datetime.now(dt.timezone.utc).isoformat()}
    private(CFG/'deployment.json',json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
