# Zapatillas Willyam Store

Tienda web responsive con backend Django 5.2 LTS y PostgreSQL 16 en AWS. El catálogo inicial incluye 30 modelos: 10 Nike Mercurial (CR7 y Neymar), 10 Adidas Nemeziz y 10 Puma. Cada ficha conserva tres fotografías reales y su referencia de procedencia. El logo original identifica la cabecera y el icono de la pestaña.

Todos los precios, la disponibilidad, los pagos, las compras al proveedor y los envíos son demostrativos. No existe conexión a una pasarela real ni un campo para recoger datos de tarjetas. No hay cobros reales.

## Funciones

Catálogo con búsqueda, marcas, suelas, tallas, rango de precios, ordenación y paginación. Ficha con galería, variantes, favoritos y elección de talla. Carrito anónimo y persistente al iniciar sesión. Registro, inicio y cierre de sesión, cambio de contraseña, código privado de recuperación de un solo uso, direcciones y exportación/eliminación de la cuenta.

Checkout con tres modalidades: flexible (20% de adelanto, 8% de recargo demostrativo), preferente (50% de adelanto, 4% de recargo) y completo (100%, sin recargo). Los porcentajes y costos se editan en Administración. El servidor calcula precios y saldo mediante Decimal, conserva el precio aceptado y evita pagos duplicados. Cada usuario ve únicamente sus pedidos.

El administrador verifica la variante y el proveedor, registra la compra, el transportista y el tracking, gestiona incidencias y cierra la entrega. Se exige completar el saldo simulado antes de entregar. Cancelar un pedido permitido devuelve el stock reservado y registra una devolución ficticia.

El panel muestra ventas, adelantos recibidos, saldos, pagos a proveedores, capital comprometido y margen estimado. El catálogo admite como máximo 30 fichas activas. El piloto acepta por defecto 3 pedidos nuevos pagados por día y 30 simultáneos; el límite de capital de demostración inicial es S/ 5000 y se puede editar. Ese monto no corresponde al presupuesto de desarrollo de S/ 100 mencionado en la propuesta conceptual.

Se incluye carga asistida por CSV o ficha manual con URL, costos y variantes. Un CSV crea borradores inactivos sujetos a revisión; no descarga páginas externas ni afirma acceso a una API de inventario. No se integró SHEIN porque el alcance aceptado se limitó expresamente a Nike, Adidas y Puma.

## Ejecución local

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_catalog
.\.venv\Scripts\python.exe manage.py bootstrap_admin --email TU_CORREO --output data/admin-private.json
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8010
```

El entorno local usa SQLite. La base de producción es PostgreSQL y no se copia desde la base local. El registro no envía correos: la recuperación disponible usa el código secreto mostrado al crear la cuenta. Un código nuevo invalida el anterior; no se guarda en texto plano. El administrador recupera su acceso desde el servidor si pierde el segundo factor.

## Despliegue inicial en AWS

La instalación se encuentra en `deploy/deploy_aws.py`. Se ejecuta como propietario en el EC2 Ubuntu existente. Crea su propio usuario de servicio, base, volumen Docker, virtualenv, Nginx y systemd. No habilita ningún servicio de DispenSalud ni comparte su base de datos. Requiere Docker, Python con venv, Nginx y Certbot ya instalados.

```powershell
.\.venv\Scripts\python.exe deploy/package.py
```

Transferir `build/willyam-store.tar.gz` al servidor y verificar su SHA256 contra `build/package.json`. Transferir también `deploy/deploy_aws.py` y ejecutar:

```sh
sudo python3 /ruta/deploy_aws.py /ruta/willyam-store.tar.gz SHA256_DEL_PAQUETE
```

El instalador se detiene si la tienda ya existe para impedir una sobrescritura accidental. Para una actualización con las mismas dependencias, generar un paquete nuevo, transferirlo junto con `deploy/update_aws.py` y ejecutar:

```sh
sudo python3 /ruta/update_aws.py /ruta/willyam-store.tar.gz SHA256_DEL_PAQUETE
```

Este actualizador verifica el paquete, guarda un respaldo privado de PostgreSQL, prepara una release nueva, ejecuta migraciones, pruebas y la comprobación de producción, y recopila los estáticos antes de activar el enlace `current`. Revoca el permiso temporal para crear la base de pruebas. Si falla el arranque o la verificación HTTP, restaura el código anterior. Las migraciones de base de datos requieren su propia estrategia de reversión y el respaldo no sustituye esa revisión. Un cambio de dependencias requiere preparar y verificar un entorno nuevo; el actualizador se detiene en ese caso. Respaldar también los archivos de `media` antes de una actualización que los modifique.

Directorio de aplicación: `/srv/willyam-store`. Entorno privado: `/etc/willyam-store/store.env`. PostgreSQL se publica solo en `127.0.0.1:5544`, contenedor `willyam-store-db` y volumen `willyam_store_postgres`. Gunicorn escucha solo en `127.0.0.1:8011`; el acceso público pasa por Nginx y HTTPS. Los archivos de producto subidos se guardan en `/srv/willyam-store/media`. El usuario de aplicación no tiene SSH ni privilegios administrativos.

El primer despliegue utiliza `https://willyam.3.139.210.116.sslip.io` para probar desde distintos equipos mientras se registra/configura el dominio comercial. El servicio DNS temporal depende de sslip.io. La IP y el nombre deben actualizarse si cambia la dirección pública del servidor.

## Conectar el dominio comercial

Confirmar la escritura definitiva y la titularidad del dominio. El logo indica `zapatillaswillyamstorel.com`; en un mensaje anterior figuraba `zaptillaswillyamstorel.com`. No se compró ni registró ningún dominio automáticamente.

En DreamHost, mantener DNS Only y crear registros A para `@` y `www` apuntando a `3.139.210.116`. Comprobar que ambos resuelvan al EC2. Añadir los dos nombres a `server_name` en el virtualhost de la tienda, emitir el certificado con Certbot, añadirlos a `STORE_ALLOWED_HOSTS` y `STORE_CSRF_ORIGINS` y elegir la dirección canónica. Validar `nginx -t`, recargar Nginx y reiniciar únicamente `willyam-store`. Mantener los dominios DispenSalud suspendidos.

## Administración y seguridad

Entrada: `/cuenta/ingresar/`. Panel: `/gestion/`. CRUD: `/administracion/`. El propietario obtiene una contraseña aleatoria en `/root/willyam-store-admin.json`; no se publica dentro del repositorio ni del sitio. Al primer acceso administrativo debe configurar TOTP con una aplicación autenticadora. Los códigos usados no se pueden repetir. No hay una cuenta pública de administrador ni una contraseña predeterminada en el catálogo.

Contraseñas Argon2, validación de 12 caracteres, limitación de intentos con django-axes, CSRF, sesiones HttpOnly/SameSite/Secure, HSTS, CSP y cabeceras contra incrustación. Las operaciones financieras usan transacciones y bloqueos PostgreSQL, importes calculados en servidor, claves de idempotencia y validaciones de estado, stock, capacidad y propiedad. CSV se valida sin ejecutar contenido; la exportación neutraliza fórmulas. Las imágenes subidas son exclusivas del personal, se verifican con Pillow y tienen límites de formato y tamaño.

`manage.py check --deploy --fail-level WARNING` debe pasar con las variables de producción. La aplicación no promete seguridad absoluta: conservar actualizaciones, copias y credenciales privadas forma parte de su operación. Este es un entorno demostrativo, no una tienda habilitada para ventas reales.

## Pruebas

```powershell
.\.venv\Scripts\python.exe manage.py test shop --noinput
```

Las pruebas verifican cálculo monetario, idempotencia, rechazos sin reserva, límites de capital/diarios, stock, cancelación y devoluciones, acceso a pedidos ajenos, CSRF, MFA, recuperación, filtros, imágenes y las 30 fichas. Dos pruebas adicionales se ejecutan en PostgreSQL: dos compradores compitiendo por la última unidad y dos pagos simultáneos con la misma clave. Los datos de prueba se guardan en una base distinta y se destruyen al terminar.

La verificación de navegador incluye registro, favoritos, compra móvil, los dos resultados del simulador, verificación administrativa, tracking, pago del saldo, entrega, incidencia, opinión, recuperación y eliminación de los datos del cliente de prueba.

## Operación y respaldo

```sh
sudo systemctl status willyam-store --no-pager
sudo journalctl -u willyam-store -n100 --no-pager
sudo docker exec willyam-store-db pg_isready -U postgres
sudo docker exec willyam-store-db pg_dump -U postgres -Fc willyam_store > RESPALDO_PRIVADO.dump
```

El destino del respaldo debe estar en un directorio privado del propietario y tener permisos 0600. Respaldar también media y `/etc/willyam-store`; esos archivos contienen datos o credenciales y no deben entrar en Git. Para detener solo la tienda: `sudo systemctl disable --now willyam-store` y `sudo docker stop willyam-store-db`. El EC2 continuará encendido y su facturación depende del plan y de los créditos.

## Referencias

Las fotografías, modelos y procedencia están documentados en `catalog/ATTRIBUTION.json`. Las tres modalidades y el flujo bajo pedido proceden del documento conceptual entregado por el propietario, adaptados al catálogo de 30 chimpunes y a pagos exclusivamente simulados. Las imágenes de diseño y el PDF originales se conservan localmente en `references/`, excluidos del paquete público y de Git.

Documentación técnica: [Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/), [django-axes](https://django-axes.readthedocs.io/), [PostgreSQL](https://www.postgresql.org/support/versioning/), [DNS temporal](https://sslip.io/).
