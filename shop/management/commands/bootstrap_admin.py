import json,secrets,os
from pathlib import Path
from django.core.management.base import BaseCommand,CommandError
from shop.models import User
class Command(BaseCommand):
    help='Crea el propietario una sola vez; guarda las credenciales en un archivo privado.'
    def add_arguments(self,parser):
        parser.add_argument('--email',required=True)
        parser.add_argument('--output',required=True)
    def handle(self,*args,**options):
        email=options['email'].strip().lower(); target=Path(options['output'])
        if User.objects.filter(email=email).exists(): raise CommandError('La cuenta ya existe; no se modifica su contrasena.')
        if target.exists(): raise CommandError('El archivo de salida ya existe.')
        password=secrets.token_urlsafe(27)+'!7aA'
        user=User.objects.create_superuser(email,password,first_name='Dante',last_name='Administrador')
        fd=os.open(str(target),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w',encoding='utf-8') as stream:
            json.dump({'email':email,'password':password,'first_login':'Al entrar en el panel, configura el segundo factor con tu aplicacion de autenticacion.','payments':'SOLO SIMULADOS'},stream,ensure_ascii=False,indent=2)
        self.stdout.write(self.style.SUCCESS('Administrador creado. Credenciales guardadas en el archivo privado indicado.'))
