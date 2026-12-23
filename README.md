<div align="center">

![Zapatillas Willyam Store: tu estilo, tu cancha, tu próxima jugada.](docs/assets/cover.png)

# Zapatillas Willyam Store

**Una tienda de fútbol con catálogo, cuentas y pedidos en una sola experiencia.**

[Ver tienda](https://willyam.3.139.210.116.sslip.io) · [Instalación](#ejecución-local) · [Despliegue en AWS](docs/DEPLOYMENT.md) · [Arquitectura](#arquitectura)

**Django 5.2 LTS · PostgreSQL 16 · AWS EC2 · Diseño responsive**

</div>

> **Proyecto académico sin fines de lucro.** Esta página web es un trabajo académico sin fines de lucro. No existe afiliación ni autorización comercial implícita de Nike, Adidas, Puma ni de proveedores. Las marcas, fotografías y demás contenidos pertenecen a sus titulares; las imágenes de variantes se muestran con fines ilustrativos. El catálogo, disponibilidad, stock, precios, compras al proveedor, pagos y envíos son simulados. El sitio no realiza ventas ni despachos reales. Este aviso informa el propósito del proyecto y no sustituye permisos/licencias de uso.

## La experiencia

Zapatillas Willyam Store reúne 60 modelos de chimpunes Nike, Adidas y Puma. Su identidad combina negro carbón, tonos carmesí y títulos con degradados, con el balón y el emblema ZWS del logo original. La ficha muestra el modelo seleccionado en un panel grande y los demás en una lista lateral con filtros de marca y tipo de suela. En celular, esa lista aparece debajo del producto. El catálogo y el proceso de compra también se adaptan a cada pantalla.

![Ficha de Nike Mercurial CR7 Born Leader con fotografías transparentes](docs/assets/product-desktop.png)

<details>
<summary><strong>Ver el inicio y la versión móvil</strong></summary>

<p align="center">
  <img src="docs/assets/home-desktop.png" alt="Inicio de la tienda en computadora" width="740">
</p>
<p align="center">
  <img src="docs/assets/home-mobile.png" alt="Inicio de la tienda en un teléfono" width="320">
</p>
<p align="center">
  <img src="docs/assets/catalog-transparent.png" alt="Catálogo con las fotografías sin fondo" width="740">
</p>
<p align="center">
  <img src="docs/assets/product-mobile.png" alt="Ficha de producto en un teléfono" width="320">
</p>

Las capturas corresponden a la aplicación implementada, con una sesión pública sin datos personales.

</details>

## Catálogo

| Marca | Selección | Anteriores | Segunda oleada | Total |
| --- | --- | ---: | ---: | ---: |
| Nike | Mercurial e Hypervenom | 10 | 10 | 20 |
| Adidas | Nemeziz, F50, Messi y X | 10 | 10 | 20 |
| Puma | Future, Ultra, King, ONE y evoSPEED | 10 | 10 | 20 |
| **Total** | **Tres marcas de fútbol** | **30** | **30** | **60** |

Cada ficha incluye galería, descripción, tecnologías, referencia del modelo, precio en soles y tallas. Los 30 modelos iniciales ofrecen cinco suelas de demostración, FG, AG, TF, IN y FG/AG. La segunda oleada incorpora 120 PNG transparentes aportados, con cuatro suelas por modelo, FG/AG, AG, TF e IN. No se añadió FG independiente porque no se proporcionó una imagen para esa opción. La galería y las tallas cambian al elegir suela, que se conserva en el carrito y el pedido. La carga inicial crea 1,890 combinaciones simuladas de modelo, suela y talla. Los precios y cantidades se pueden modificar desde Administración. Las referencias externas describen los modelos o sus familias y no acreditan inventario ni disponibilidad comercial de cada combinación.

La segunda oleada se define en [second_wave.py](shop/second_wave.py). El [registro de imágenes](catalog/second-wave-assets.json) conserva el nombre de origen y la huella de cada archivo. Para repetir la importación de los PNG desde su carpeta original, ejecuta `python -m scripts.import_second_wave "ruta/a/SEGUNDA OLEADA"` desde la raíz del proyecto. Después ejecuta `python manage.py seed_catalog` para cargar los modelos sin sobrescribir precios existentes.

El inicio ahora presenta un carrusel con tres campañas de Nike, adidas y PUMA. Cambia automáticamente cada 30 segundos. Sus controles permiten avanzar, elegir una imagen o pausar la rotación. En la pantalla pequeña, las imágenes y los botones se reorganizan para mantener legibles los nombres y los enlaces.

El inicio incluye accesos al catálogo por tipo de cancha y una sección con los últimos seis modelos visitados. En el catálogo puedes quitar filtros individuales, elegir vista de lista o cuadrícula y comparar hasta tres modelos. Las fichas ofrecen un visor de fotos, enlaces a sus secciones y una guía ilustrada para medir el pie. La vista, la comparación y el historial se guardan en el navegador; el historial se puede limpiar desde el inicio.

La guía de superficies distingue FG para césped natural firme, AG para césped artificial, TF para turf de césped corto e IN para superficies interiores lisas. FG/AG se muestra solo cuando el modelo está identificado para ambas superficies. Consulta las guías de [adidas Soccer](https://www.adidas.com/us/soccer), [Turf Cleats](https://www.adidas.com/us/cleats-turf) y [Indoor Soccer Shoes](https://www.adidas.com/us/soccer-shoes-indoor). La compatibilidad de cada variante se registra en su modelo y no se infiere a partir de la marca.

## Funcionalidades

| Para el cliente | Para administración |
| --- | --- |
| Registro e ingreso por correo y contraseña | Acceso administrativo con segundo factor TOTP |
| Búsqueda, filtros, ordenación y paginación | Productos, fotografías, variantes y proveedores |
| Favoritos y carrito que se conserva al ingresar | Verificación de disponibilidad y costo del proveedor |
| Direcciones y elección de modalidad de pago | Compra al proveedor, transportista y seguimiento |
| Simulador de pagos aprobados o rechazados | Ventas, adelantos, saldos y capital comprometido |
| Pedidos, saldo pendiente e incidencias | Gestión de incidencias y respuestas |
| Opiniones después de recibir un pedido | Importación asistida por CSV con revisión previa |
| Recuperación, exportación y eliminación de cuenta | Límites de pedidos diarios, simultáneos y capital |

### Tres modalidades, un cálculo en el servidor

Ejemplo con un precio base de **S/ 250.00**, una unidad y sin costo de envío:

| Modalidad | Recargo de demostración | Total | Adelanto | Saldo |
| --- | ---: | ---: | ---: | ---: |
| Flexible | 8 % | S/ 270.00 | 20 %: S/ 54.00 | S/ 216.00 |
| Preferente | 4 % | S/ 260.00 | 50 %: S/ 130.00 | S/ 130.00 |
| Completo | 0 % | S/ 250.00 | 100 %: S/ 250.00 | S/ 0.00 |

Los porcentajes son configurables. El backend calcula los importes con `Decimal` y conserva el precio aceptado en el pedido. Las transacciones, los bloqueos de PostgreSQL y las claves de idempotencia evitan duplicar una operación o reservar dos veces la última unidad.

El flujo permite confirmar el adelanto simulado, verificar al proveedor, registrar la compra, despachar, completar el saldo y entregar. Una cancelación permitida restituye la reserva y registra una devolución ficticia.

## Arquitectura

```mermaid
flowchart LR
    C["Computadora o teléfono"] -->|"HTTPS"| N["Nginx"]
    N --> G["Gunicorn · 127.0.0.1:8011"]
    G --> D["Django · vistas y reglas del negocio"]
    D -->|"Transacciones y bloqueos"| P[("PostgreSQL 16 · Docker")]
    N --> A["Estáticos y fotografías públicas"]
    D --> M["Archivos de producto verificados"]
    E["Variables privadas del servidor"] -.-> D
```

La interfaz usa plantillas Django, CSS y JavaScript propio. SQLite permite ejecutar el proyecto localmente; PostgreSQL sostiene el despliegue en AWS. Nginx recibe el tráfico HTTPS y los puertos del backend y la base solo escuchan en la interfaz local del servidor.

```text
STORE-WDG/
├── catalog/             # Catálogo inicial y procedencia de fotografías
├── config/              # Configuración, rutas y WSGI/ASGI
├── deploy/              # Empaquetado, instalación y actualización en AWS
├── docs/                # Guía de despliegue y recursos del README
├── shop/
│   ├── management/      # Catálogo inicial y creación del administrador
│   ├── migrations/      # Evolución de la base de datos
│   ├── models.py        # Usuarios, productos, pedidos y pagos simulados
│   ├── services.py      # Precios, reservas, pagos y estados del pedido
│   ├── views.py         # Tienda, cuenta y gestión
│   └── tests.py         # Pruebas de negocio, permisos y concurrencia
├── static/store/        # Logo, estilos, JavaScript y fotografías
├── templates/           # Páginas públicas y paneles
├── manage.py
└── requirements.txt
```

## Ejecución local

Requisitos: **Python 3.12 o superior**, Git y acceso para instalar las dependencias. La verificación local se realizó con Python 3.13.

```powershell
git clone https://github.com/DanteDGRTX/STORE-WDG.git
cd STORE-WDG
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_catalog
.\.venv\Scripts\python.exe manage.py bootstrap_admin --email TU_CORREO --output data/admin-private.json
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8011
```

En Windows, después de completar la instalación, abre `iniciar-local.cmd` con doble clic. El navegador se abrirá cuando la tienda esté lista. Mantén abierta la ventana del servidor mientras usas [localhost:8011](http://127.0.0.1:8011/). También puedes iniciar el servidor con el último comando del bloque anterior.

Reemplaza `TU_CORREO` por el correo del propietario. El comando de administración genera una contraseña aleatoria y la guarda en un archivo privado dentro de `data/`, excluido de Git. Al ingresar a administración por primera vez, se configura una aplicación autenticadora.

<details>
<summary><strong>Comandos equivalentes para Linux y macOS</strong></summary>

```sh
git clone https://github.com/DanteDGRTX/STORE-WDG.git
cd STORE-WDG
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_catalog
.venv/bin/python manage.py bootstrap_admin --email TU_CORREO --output data/admin-private.json
.venv/bin/python manage.py runserver 127.0.0.1:8011
```

</details>

| Sección | Ruta |
| --- | --- |
| Inicio y catálogo | `/` y `/productos/` |
| Ingreso y cuenta | `/cuenta/ingresar/` y `/cuenta/` |
| Gestión del negocio | `/gestion/` |
| Administración de datos | `/administracion/` |
| Comprobación HTTP | `/salud/` |

El registro no envía correos de recuperación. La aplicación entrega un código privado de un solo uso al crear la cuenta; debe guardarse. Un código nuevo invalida el anterior y el servidor conserva su hash.

## Seguridad implementada

- Contraseñas con Argon2 y validación de un mínimo de 12 caracteres.
- Limitación de intentos de ingreso y segundo factor TOTP para el personal.
- Protección CSRF y comprobación de que cada usuario sea propietario de sus pedidos.
- Cookies `Secure`, `HttpOnly` y `SameSite`, HSTS y cabeceras CSP en producción.
- Cálculos monetarios en el servidor, validación de estados y pagos idempotentes.
- Bloqueos y transacciones para stock, límites de pedidos y capital.
- Verificación de formato y tamaño de las imágenes subidas por el personal.
- CSV revisado antes de activar productos y exportaciones que neutralizan fórmulas.
- Credenciales, bases, respaldos y archivos de usuarios excluidos del repositorio.

La recuperación administrativa si se pierde el segundo factor requiere acceso del propietario al servidor. La operación del sitio incluye mantener actualizaciones y copias privadas; las medidas implementadas no sustituyen ese mantenimiento.

## Pruebas y validación

```powershell
.\.venv\Scripts\python.exe manage.py test shop --noinput
```

**La suite incluye pruebas automatizadas.** La suite cubre precios y redondeos, pagos rechazados, idempotencia, stock, límites, cancelaciones, permisos, CSRF, MFA, recuperación, filtros, las 60 fichas del catálogo y la transparencia de las imágenes. Dos pruebas de concurrencia requieren PostgreSQL y se omiten al usar SQLite.

La validación de navegador recorrió registro, favoritos, carrito, compra, rechazo y aprobación simulados, gestión del proveedor, seguimiento, saldo, entrega, incidencias, opiniones, recuperación y eliminación de la cuenta de prueba. También se verificó el acceso público HTTPS y la visualización en computadora y móvil.

## AWS y dominio

La tienda está desplegada con Nginx, Gunicorn, systemd y PostgreSQL en el EC2 del propietario. Su dirección temporal es [willyam.3.139.210.116.sslip.io](https://willyam.3.139.210.116.sslip.io). El dominio comercial mostrado en la identidad, `zapatillaswillyamstorel.com`, está pendiente de conexión.

La [guía de despliegue](docs/DEPLOYMENT.md) documenta instalación, variables, actualización con respaldo, configuración DNS, HTTPS, registros y restauración. El servidor de desarrollo de Django se usa únicamente para trabajar en local.

## Fotografías e identidad

El logo fue proporcionado por el propietario. Las 90 fotografías iniciales conservan sus fuentes en [ATTRIBUTION.json](catalog/ATTRIBUTION.json); [products.json](catalog/products.json) contiene las fichas iniciales. Las versiones sin fondo se documentan en [cutouts.json](catalog/cutouts.json). Los 120 PNG de la segunda oleada proceden de los archivos aportados por el propietario y se registran en [second-wave-assets.json](catalog/second-wave-assets.json). Sus referencias de investigación describen los modelos o las familias. La procedencia del archivo no acredita derechos de uso comercial.

Nike, Adidas, Puma y los modelos se identifican para describir el catálogo de demostración. La atribución de una imagen no equivale a conceder derechos de uso comercial y este repositorio no declara afiliación con las marcas. No se ha añadido una licencia general que otorgue derechos sobre los recursos de terceros.

---

<p align="center"><strong>ZWS · Tres marcas. Tu próxima jugada.</strong><br>Precios en soles peruanos · Compras y pagos de demostración</p>
