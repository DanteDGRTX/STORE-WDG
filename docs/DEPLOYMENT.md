# Despliegue y operación en AWS

Esta guía describe la instalación de Zapatillas Willyam Store en el EC2 Ubuntu existente. El servicio utiliza sus propios archivos, usuario de Linux, PostgreSQL y volumen de datos. Todos los pagos de la aplicación son simulados.

## Componentes del despliegue

| Componente | Ubicación o nombre |
| --- | --- |
| Aplicación y versiones | `/srv/willyam-store` |
| Versión activa | `/srv/willyam-store/current` |
| Entorno de Python | `/srv/willyam-store/venv` |
| Configuración privada | `/etc/willyam-store/store.env` |
| Usuario sin inicio de sesión | `willyam-store` |
| Servicio systemd | `willyam-store.service` |
| Gunicorn | `127.0.0.1:8011` |
| PostgreSQL 16 | Contenedor `willyam-store-db` |
| Puerto local de PostgreSQL | `127.0.0.1:5544` |
| Base y rol de aplicación | `willyam_store` / `willyam_app` |
| Volumen de PostgreSQL | `willyam_store_postgres` |
| Archivos de producto subidos | `/srv/willyam-store/media` |
| Virtualhost de Nginx | `/etc/nginx/conf.d/willyam-store.conf` |
| Informe de versión | `/etc/willyam-store/deployment.json` |

El rol de la aplicación no es superusuario ni puede crear roles o bases durante la operación normal. El actualizador le permite crear la base de pruebas temporalmente y revoca ese permiso al terminar.

## Requisitos del servidor

Se necesitan Ubuntu con systemd, Python con `venv`, Docker, Nginx y Certbot ya instalados, permisos administrativos del propietario y puertos 80/443 disponibles para la web. No se debe exponer el puerto 5544 de PostgreSQL ni el 8011 de Gunicorn en el grupo de seguridad de EC2.

Los scripts están preparados para el servidor existente y su IP pública. Revisar `HOST` en `deploy/deploy_aws.py` y la dirección de salud en `deploy/update_aws.py` antes de instalarlos en otro EC2. Una IP pública distinta requiere actualizar DNS, certificados y nombres permitidos.

## Instalación inicial

1. Clonar el repositorio e instalar las dependencias en un entorno local.
2. Crear el paquete:

   ```powershell
   .\.venv\Scripts\python.exe deploy/package.py
   ```

   El resultado es `build/willyam-store.tar.gz`. `build/package.json` contiene el SHA-256 y el tamaño. El paquete incorpora código, catálogo y estáticos; excluye bases de datos, secretos y archivos privados.

3. Transferir el paquete y `deploy/deploy_aws.py` por SCP/SFTP con la cuenta del propietario. La clave privada SSH permanece en su equipo.
4. Ejecutar en el EC2, sustituyendo las rutas y el hash:

   ```sh
   sudo python3 /ruta/deploy_aws.py /ruta/willyam-store.tar.gz SHA256_DEL_PAQUETE
   ```

El instalador verifica el hash, crea el entorno separado, genera los secretos, inicia PostgreSQL, ejecuta migraciones, carga el catálogo inicial, recopila estáticos, comprueba producción, ejecuta la suite y configura Gunicorn, Nginx y HTTPS. Se detiene si ya existe `/srv/willyam-store` o `/etc/willyam-store`.

El script inicial está adaptado al EC2 del propietario: utiliza el correo administrativo configurado en su código y el nombre temporal `willyam.3.139.210.116.sslip.io`. Para reutilizarlo, revisar esos datos antes de la instalación. La contraseña administrativa se genera aleatoriamente en `/root/willyam-store-admin.json`, con acceso exclusivo del propietario. Ese archivo no se publica ni se comparte.

La instalación inicial ya fue realizada. Para la tienda existente se utiliza el procedimiento de actualización.

## Variables de configuración

`config/store_settings.py` lee las variables del proceso. No carga automáticamente archivos `.env`. En producción systemd utiliza el archivo privado `/etc/willyam-store/store.env`.

| Variable | Uso |
| --- | --- |
| `STORE_DEBUG` | Debe ser `0` en producción |
| `STORE_SECRET_KEY` | Secreto aleatorio obligatorio cuando DEBUG está desactivado |
| `STORE_ALLOWED_HOSTS` | Nombres de dominio permitidos, separados por comas |
| `STORE_CSRF_ORIGINS` | Orígenes HTTPS completos, separados por comas |
| `STORE_DOMAIN` | Nombre comercial mostrado en la cabecera |
| `STORE_DATA_DIR` | Directorio de datos privado del servicio |
| `STORE_MEDIA_DIR` | Directorio para fotografías subidas por el personal |
| `STORE_DB_NAME` | Nombre de la base PostgreSQL; activa este motor |
| `STORE_DB_USER` / `STORE_DB_PASSWORD` | Credenciales privadas del rol de aplicación |
| `STORE_DB_HOST` / `STORE_DB_PORT` | Dirección y puerto locales de PostgreSQL |

Si `STORE_DB_NAME` no está definida, el entorno local utiliza SQLite dentro de `data/`. No copiar esa base al servidor de producción. El modo de pagos simulados está fijado en el código; este proyecto no contiene una integración de cobros reales.

## Actualizar la tienda existente

1. Guardar los cambios y revisar las migraciones.
2. Generar un paquete nuevo y transferirlo junto con `deploy/update_aws.py`.
3. Conservar una copia privada de `media` cuando la actualización pueda modificar archivos.
4. Ejecutar:

   ```sh
   sudo python3 /ruta/update_aws.py /ruta/willyam-store.tar.gz SHA256_DEL_PAQUETE
   ```

El actualizador crea `releases/reviewed-<hash>`, verifica el contenido y guarda un `pg_dump` privado en `/etc/willyam-store/backups/`. Ejecuta migraciones, estáticos, `check --deploy` y las pruebas sobre una base independiente. Solo después cambia el enlace `current`, reinicia el servicio de la tienda y recarga Nginx.

Si el arranque o la comprobación HTTPS falla, intenta restaurar el enlace y la configuración anteriores. **Ese retorno revierte el código, no las migraciones de la base.** Una migración requiere planificar su compatibilidad y su reversión; el respaldo previo permite recuperar datos si corresponde.

El actualizador rechaza cambios en `requirements.txt`: en ese caso debe prepararse y validarse un entorno de Python nuevo antes de activar la versión. También rechaza reutilizar el directorio de una release existente.

Resultados de la última actualización:

```sh
sudo cat /etc/willyam-store/deployment.json
sudo cat /etc/willyam-store/test-output.txt
sudo systemctl status willyam-store --no-pager
```

## Dominio comercial y HTTPS

La dirección temporal permite usar la aplicación antes de conectar el dominio comercial. Depende del DNS de sslip.io y de que la IP pública del servidor se mantenga.

Para conectar `zapatillaswillyamstorel.com`:

1. Verificar que el propietario tenga registrado el dominio con esa escritura.
2. En el proveedor DNS, crear registros A para `@` y `www` hacia la IP pública del EC2. La configuración prevista en DreamHost es DNS Only.
3. Comprobar que ambos nombres resuelvan al servidor.
4. Agregarlos a `server_name` del virtualhost exclusivo de la tienda.
5. Emitir el certificado con Certbot para ambos nombres y configurar sus rutas en Nginx.
6. Añadirlos a `STORE_ALLOWED_HOSTS` y sus direcciones `https://...` a `STORE_CSRF_ORIGINS`.
7. Elegir el dominio principal y configurar la redirección del otro nombre.
8. Validar y recargar:

   ```sh
   sudo nginx -t
   sudo systemctl reload nginx
   sudo systemctl restart willyam-store
   ```

Comprobar HTTPS, registro, ingreso y formularios después del cambio. Mantener la renovación automática de Certbot. El registro o la compra de un dominio no forma parte de estos scripts.

## Administración

El propietario ingresa en `/cuenta/ingresar/`. `/gestion/` reúne el flujo de pedidos y los indicadores; `/administracion/` permite mantener los datos. El primer acceso del personal exige configurar TOTP con una aplicación autenticadora.

No existe una cuenta administrativa pública. La contraseña inicial y el secreto del autenticador deben conservarse fuera de Git. Si se pierde el segundo factor, la recuperación del administrador requiere acceso autorizado al servidor.

El correo y teléfono de contacto, los recargos, el envío y los límites se editan en la configuración de tienda. El capital inicial de S/ 5000, los 3 pedidos nuevos pagados por día y los 30 simultáneos son parámetros demostrativos, no una declaración del capital real del negocio.

## Registros y comprobaciones

```sh
sudo systemctl status willyam-store --no-pager
sudo journalctl -u willyam-store -n 100 --no-pager
sudo nginx -t
sudo docker exec willyam-store-db pg_isready -U postgres
curl -fsS https://willyam.3.139.210.116.sslip.io/salud/
```

La ruta `/salud/` verifica la respuesta HTTP de la aplicación. No reemplaza `pg_isready` ni una prueba funcional de la base de datos.

La comprobación de seguridad de Django debe ejecutarse con las variables de producción cargadas:

```sh
/srv/willyam-store/venv/bin/python /srv/willyam-store/current/manage.py check --deploy --fail-level WARNING
```

Ejecutarla sin el entorno real puede activar los valores locales y no valida la configuración del servicio.

## Respaldar y restaurar

Guardar las copias en un directorio privado, fuera del repositorio y de las rutas web:

```sh
sudo install -d -m 700 /root/willyam-store-backups
sudo sh -c 'umask 077; docker exec willyam-store-db pg_dump -U postgres -Fc willyam_store > /root/willyam-store-backups/store.dump'
sudo tar -czf /root/willyam-store-backups/config-media.tar.gz /etc/willyam-store /srv/willyam-store/media
sudo chmod 600 /root/willyam-store-backups/config-media.tar.gz
```

Las copias contienen datos personales o credenciales. Mantener también una copia privada fuera del EC2 y verificar periódicamente su restauración. No se ha configurado un calendario automático de respaldos.

Para recuperar una base, detener las escrituras de la tienda, conservar la base actual y restaurar primero en una base nueva de recuperación:

```sh
sudo systemctl stop willyam-store
sudo docker exec willyam-store-db createdb -U postgres -O willyam_app willyam_store_recovery
sudo sh -c 'docker exec -i willyam-store-db pg_restore -U postgres --exit-on-error -d willyam_store_recovery < /root/willyam-store-backups/store.dump'
```

Verificar el contenido y las migraciones, apuntar `STORE_DB_NAME` a la base recuperada y reiniciar `willyam-store`. Restaurar los archivos de producto correspondientes y sus permisos cuando sea necesario. No sobrescribir una base activa sin una copia verificable y una decisión del propietario.

## Detener solo esta tienda

```sh
sudo systemctl disable --now willyam-store
sudo docker stop willyam-store-db
```

Esto no elimina la base ni su volumen. El EC2 continúa encendido y puede seguir generando consumo de AWS. El contenedor tiene su política de reinicio propia; para mantenerlo detenido tras reinicios del host, revisar también esa política.

## Referencias técnicas

- [Lista de despliegue de Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
- [django-axes](https://django-axes.readthedocs.io/)
- [Versiones soportadas de PostgreSQL](https://www.postgresql.org/support/versioning/)
- [DNS temporal sslip.io](https://sslip.io/)
