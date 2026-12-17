# Guía Gemini para imágenes de variantes de suela

Este catálogo tiene **30 modelos**, y ahora incluye los cinco tipos de suela (FG, AG, TF, IN y FG/AG) en cada ficha. Se integraron **120 PNG ilustrativos**, cuatro por modelo, conservando la opción base existente. Los archivos están en `static/store/surface-variants/`; `catalog/products.json` relaciona cada ruta con su modelo y código de suela.

## Flujo de trabajo en Gemini

1. Abre Gemini con tu cuenta Google AI Pro (no necesitas API key ni usar OpenAI API). Selecciona la herramienta de imágenes disponible. Google indica que Gemini puede usar imágenes de referencia, pedir fondo transparente y, en Pro, generar hasta 10 imágenes en una solicitud; aplica límites de uso que pueden cambiar. Para que el tipo de suela sea preciso, pide **una variante por imagen**.
2. Adjunta como referencia la imagen principal del modelo que aparece en la tabla. Si puedes, adjunta también una foto autorizada de la suela real objetivo.
3. Copia el prompt base de abajo, reemplazando `[MODELO]`, `[CÓDIGO]` y `[DESCRIPCIÓN DE SUELA]`. Descarga el resultado como PNG con transparencia y cámbiale el nombre exacto de la tabla.
4. Sube los PNG al repositorio conservando la ruta completa `static/store/surface-variants/`. Cuando estén disponibles en los archivos compartidos, se pueden enlazar al catálogo y ejecutar el seed.

## Prompt base (una sola imagen cada vez)

```text
Edita la bota de fútbol de la imagen de referencia para crear una representación conceptual de la variante de suela [CÓDIGO] para el modelo [MODELO]. Cambia únicamente la placa y el patrón de tracción de la suela para que corresponda a esta descripción: [DESCRIPCIÓN DE SUELA].

Conserva exactamente la silueta del upper, el cuello, cordones, colores, materiales, estampado y logotipos que sí se vean en la referencia. Mantén el mismo modelo y colorway; no inventes logotipos, texto, accesorios ni una marca/modelo distinto. Si no puedes conservar un detalle fiel, déjalo sin añadir texto.

Presenta una sola bota, centrada, aislada, en ángulo lateral de tres cuartos donde se vea bien tanto el upper como la suela y los tacos. Estética de fotografía de producto de tienda online, luz de estudio suave y sombra mínima. Fondo realmente transparente con canal alfa; exporta PNG cuadrado o 4:3, alta resolución. Sin caja, sin pie, sin césped, sin cancha, sin otras botas, sin texto, sin marcas de agua ni elementos decorativos.

Esto es un mockup visual conceptual, no una fotografía oficial ni confirmación de que esta combinación de modelo y placa exista. No cambies nada fuera de la suela.
```

## Descripción para `[DESCRIPCIÓN DE SUELA]`

- **FG:** placa para césped natural firme; tacos moldeados de longitud media, cónicos y/o laminados, distribuidos para tracción en suelo firme.
- **AG:** placa para césped artificial moderno; más tacos, cortos, mayormente redondeados y repartidos de manera uniforme.
- **TF:** suela baja de goma con muchos pequeños tacos/nódulos; para turf artificial corto.
- **IN:** suela plana de goma para cancha lisa/futsal, con dibujo de agarre y sin tacos que sobresalgan.
- **FG/AG:** placa híbrida de uso mixto, patrón de tacos moderado y distribuido; no la presentes como universal ni añadas especificaciones de seguridad. El diseño real depende del fabricante.

**Control de calidad:** si Gemini cambia el upper/color, muestra una suela incorrecta o no entrega alfa transparente, no uses ese archivo como foto de producto. Reintenta con “corrige solo la suela; congela todo lo demás” o usa una referencia adicional. En la página, todas las variantes usan el mismo texto de imagen referencial; el pie de página aclara que imágenes, disponibilidad y stock son demostrativos. Verifica con el proveedor la compatibilidad física antes de presentarla como especificación de producto real.

## Lista de variantes y nombres de archivo

Ruta de salida para todas: `static/store/surface-variants/`. Usa exactamente el código en mayúsculas. La imagen de referencia está en `static/` y aparece en la tercera columna. La variante base indicada ya existe y no se vuelve a generar.

| Modelo del catálogo | Base existente | Foto de referencia | Archivo de variante integrado |
|---|---:|---|---|
| Nike Mercurial Superfly IV CR7 Savage Beauty (`nike-mercurial-cr7-savage-beauty`) | AG | `store/products/nike-mercurial-cr7-savage-beauty-1.jpg` | `nike-mercurial-cr7-savage-beauty-FG.png` (FG)<br>`nike-mercurial-cr7-savage-beauty-TF.png` (TF)<br>`nike-mercurial-cr7-savage-beauty-IN.png` (IN)<br>`nike-mercurial-cr7-savage-beauty-FG-AG.png` (FG/AG) |
| Nike Mercurial Superfly IV CR7 Natural Diamond (`nike-mercurial-cr7-natural-diamond`) | AG | `store/products/nike-mercurial-cr7-natural-diamond-1.jpg` | `nike-mercurial-cr7-natural-diamond-FG.png` (FG)<br>`nike-mercurial-cr7-natural-diamond-TF.png` (TF)<br>`nike-mercurial-cr7-natural-diamond-IN.png` (IN)<br>`nike-mercurial-cr7-natural-diamond-FG-AG.png` (FG/AG) |
| Nike Mercurial Superfly V CR7 Discovery (`nike-mercurial-cr7-discovery`) | FG | `store/products/nike-mercurial-cr7-discovery-1.jpg` | `nike-mercurial-cr7-discovery-AG.png` (AG)<br>`nike-mercurial-cr7-discovery-TF.png` (TF)<br>`nike-mercurial-cr7-discovery-IN.png` (IN)<br>`nike-mercurial-cr7-discovery-FG-AG.png` (FG/AG) |
| Nike Mercurial Superfly V CR7 Forged for Greatness (`nike-mercurial-cr7-forged-for-greatness`) | FG | `store/products/nike-mercurial-cr7-forged-for-greatness-1.jpg` | `nike-mercurial-cr7-forged-for-greatness-AG.png` (AG)<br>`nike-mercurial-cr7-forged-for-greatness-TF.png` (TF)<br>`nike-mercurial-cr7-forged-for-greatness-IN.png` (IN)<br>`nike-mercurial-cr7-forged-for-greatness-FG-AG.png` (FG/AG) |
| Nike Mercurial Superfly 6 CR7 Born Leader (`nike-mercurial-cr7-born-leader`) | FG | `store/products/nike-mercurial-cr7-born-leader-1.jpg` | `nike-mercurial-cr7-born-leader-AG.png` (AG)<br>`nike-mercurial-cr7-born-leader-TF.png` (TF)<br>`nike-mercurial-cr7-born-leader-IN.png` (IN)<br>`nike-mercurial-cr7-born-leader-FG-AG.png` (FG/AG) |
| Nike Mercurial Superfly V NJR Written in the Stars (`nike-mercurial-neymar-written-in-the-stars`) | FG | `store/products/nike-mercurial-neymar-written-in-the-stars-1.jpg` | `nike-mercurial-neymar-written-in-the-stars-AG.png` (AG)<br>`nike-mercurial-neymar-written-in-the-stars-TF.png` (TF)<br>`nike-mercurial-neymar-written-in-the-stars-IN.png` (IN)<br>`nike-mercurial-neymar-written-in-the-stars-FG-AG.png` (FG/AG) |
| Nike Mercurial Vapor XI NJR Puro Fenômeno (`nike-mercurial-neymar-puro-fenomeno`) | FG | `store/products/nike-mercurial-neymar-puro-fenomeno-1.jpg` | `nike-mercurial-neymar-puro-fenomeno-AG.png` (AG)<br>`nike-mercurial-neymar-puro-fenomeno-TF.png` (TF)<br>`nike-mercurial-neymar-puro-fenomeno-IN.png` (IN)<br>`nike-mercurial-neymar-puro-fenomeno-FG-AG.png` (FG/AG) |
| Nike Mercurial Vapor 12 NJR Meu Jogo (`nike-mercurial-neymar-meu-jogo`) | FG | `store/products/nike-mercurial-neymar-meu-jogo-1.jpg` | `nike-mercurial-neymar-meu-jogo-AG.png` (AG)<br>`nike-mercurial-neymar-meu-jogo-TF.png` (TF)<br>`nike-mercurial-neymar-meu-jogo-IN.png` (IN)<br>`nike-mercurial-neymar-meu-jogo-FG-AG.png` (FG/AG) |
| Nike Mercurial Vapor 12 NJR Silêncio (`nike-mercurial-neymar-silencio`) | FG | `store/products/nike-mercurial-neymar-silencio-1.jpg` | `nike-mercurial-neymar-silencio-AG.png` (AG)<br>`nike-mercurial-neymar-silencio-TF.png` (TF)<br>`nike-mercurial-neymar-silencio-IN.png` (IN)<br>`nike-mercurial-neymar-silencio-FG-AG.png` (FG/AG) |
| Nike Mercurial Vapor 13 NJR Jogo Prismático (`nike-mercurial-neymar-jogo-prismatico`) | FG | `store/products/nike-mercurial-neymar-jogo-prismatico-1.jpg` | `nike-mercurial-neymar-jogo-prismatico-AG.png` (AG)<br>`nike-mercurial-neymar-jogo-prismatico-TF.png` (TF)<br>`nike-mercurial-neymar-jogo-prismatico-IN.png` (IN)<br>`nike-mercurial-neymar-jogo-prismatico-FG-AG.png` (FG/AG) |
| Adidas Nemeziz 17.1 Dust Storm (`adidas-nemeziz-17-1-dust-storm`) | FG | `store/products/adidas-nemeziz-17-1-dust-storm-1.jpg` | `adidas-nemeziz-17-1-dust-storm-AG.png` (AG)<br>`adidas-nemeziz-17-1-dust-storm-TF.png` (TF)<br>`adidas-nemeziz-17-1-dust-storm-IN.png` (IN)<br>`adidas-nemeziz-17-1-dust-storm-FG-AG.png` (FG/AG) |
| Adidas Nemeziz 17+ 360 Agility Dust Storm (`adidas-nemeziz-17-plus-dust-storm`) | FG | `store/products/adidas-nemeziz-17-plus-dust-storm-1.jpg` | `adidas-nemeziz-17-plus-dust-storm-AG.png` (AG)<br>`adidas-nemeziz-17-plus-dust-storm-TF.png` (TF)<br>`adidas-nemeziz-17-plus-dust-storm-IN.png` (IN)<br>`adidas-nemeziz-17-plus-dust-storm-FG-AG.png` (FG/AG) |
| Adidas Nemeziz Messi 17.1 Cold Blooded (`adidas-nemeziz-messi-17-1-cold-blooded`) | FG | `store/products/adidas-nemeziz-messi-17-1-cold-blooded-1.jpg` | `adidas-nemeziz-messi-17-1-cold-blooded-AG.png` (AG)<br>`adidas-nemeziz-messi-17-1-cold-blooded-TF.png` (TF)<br>`adidas-nemeziz-messi-17-1-cold-blooded-IN.png` (IN)<br>`adidas-nemeziz-messi-17-1-cold-blooded-FG-AG.png` (FG/AG) |
| Adidas Nemeziz 18.1 Energy Mode (`adidas-nemeziz-18-1-energy-mode`) | FG | `store/products/adidas-nemeziz-18-1-energy-mode-1.jpg` | `adidas-nemeziz-18-1-energy-mode-AG.png` (AG)<br>`adidas-nemeziz-18-1-energy-mode-TF.png` (TF)<br>`adidas-nemeziz-18-1-energy-mode-IN.png` (IN)<br>`adidas-nemeziz-18-1-energy-mode-FG-AG.png` (FG/AG) |
| Adidas Nemeziz 18+ Team Mode (`adidas-nemeziz-18-plus-team-mode`) | FG | `store/products/adidas-nemeziz-18-plus-team-mode-1.jpg` | `adidas-nemeziz-18-plus-team-mode-AG.png` (AG)<br>`adidas-nemeziz-18-plus-team-mode-TF.png` (TF)<br>`adidas-nemeziz-18-plus-team-mode-IN.png` (IN)<br>`adidas-nemeziz-18-plus-team-mode-FG-AG.png` (FG/AG) |
| Adidas Nemeziz 19.1 Hard Wired (`adidas-nemeziz-19-1-hard-wired`) | FG | `store/products/adidas-nemeziz-19-1-hard-wired-1.png` | `adidas-nemeziz-19-1-hard-wired-AG.png` (AG)<br>`adidas-nemeziz-19-1-hard-wired-TF.png` (TF)<br>`adidas-nemeziz-19-1-hard-wired-IN.png` (IN)<br>`adidas-nemeziz-19-1-hard-wired-FG-AG.png` (FG/AG) |
| Adidas Nemeziz 19+ Mutator (`adidas-nemeziz-19-plus-mutator`) | FG | `store/products/adidas-nemeziz-19-plus-mutator-1.jpg` | `adidas-nemeziz-19-plus-mutator-AG.png` (AG)<br>`adidas-nemeziz-19-plus-mutator-TF.png` (TF)<br>`adidas-nemeziz-19-plus-mutator-IN.png` (IN)<br>`adidas-nemeziz-19-plus-mutator-FG-AG.png` (FG/AG) |
| Adidas Nemeziz 19.1 Mutator (`adidas-nemeziz-19-1-mutator`) | FG | `store/products/adidas-nemeziz-19-1-mutator-1.jpg` | `adidas-nemeziz-19-1-mutator-AG.png` (AG)<br>`adidas-nemeziz-19-1-mutator-TF.png` (TF)<br>`adidas-nemeziz-19-1-mutator-IN.png` (IN)<br>`adidas-nemeziz-19-1-mutator-FG-AG.png` (FG/AG) |
| Adidas Nemeziz+ Precision to Blur (`adidas-nemeziz-plus-precision-to-blur`) | FG | `store/products/adidas-nemeziz-plus-precision-to-blur-1.jpg` | `adidas-nemeziz-plus-precision-to-blur-AG.png` (AG)<br>`adidas-nemeziz-plus-precision-to-blur-TF.png` (TF)<br>`adidas-nemeziz-plus-precision-to-blur-IN.png` (IN)<br>`adidas-nemeziz-plus-precision-to-blur-FG-AG.png` (FG/AG) |
| Adidas Nemeziz.1 Superlative (`adidas-nemeziz-1-superlative`) | FG | `store/products/adidas-nemeziz-1-superlative-1.jpg` | `adidas-nemeziz-1-superlative-AG.png` (AG)<br>`adidas-nemeziz-1-superlative-TF.png` (TF)<br>`adidas-nemeziz-1-superlative-IN.png` (IN)<br>`adidas-nemeziz-1-superlative-FG-AG.png` (FG/AG) |
| Puma Ultra 1.2 Spectra (`puma-ultra-1-2-spectra`) | FG | `store/products/puma-ultra-1-2-spectra-1.jpg` | `puma-ultra-1-2-spectra-AG.png` (AG)<br>`puma-ultra-1-2-spectra-TF.png` (TF)<br>`puma-ultra-1-2-spectra-IN.png` (IN)<br>`puma-ultra-1-2-spectra-FG-AG.png` (FG/AG) |
| Puma Ultra Ultimate Energy (`puma-ultra-ultimate-energy`) | FG | `store/products/puma-ultra-ultimate-energy-1.jpg` | `puma-ultra-ultimate-energy-AG.png` (AG)<br>`puma-ultra-ultimate-energy-TF.png` (TF)<br>`puma-ultra-ultimate-energy-IN.png` (IN)<br>`puma-ultra-ultimate-energy-FG-AG.png` (FG/AG) |
| Puma Ultra 6 Ultimate Untamed (`puma-ultra-6-ultimate-untamed`) | FG | `store/products/puma-ultra-6-ultimate-untamed-1.jpg` | `puma-ultra-6-ultimate-untamed-AG.png` (AG)<br>`puma-ultra-6-ultimate-untamed-TF.png` (TF)<br>`puma-ultra-6-ultimate-untamed-IN.png` (IN)<br>`puma-ultra-6-ultimate-untamed-FG-AG.png` (FG/AG) |
| Puma Future Z 2.3 Instinct (`puma-future-z-2-3-instinct`) | FG | `store/products/puma-future-z-2-3-instinct-1.jpg` | `puma-future-z-2-3-instinct-AG.png` (AG)<br>`puma-future-z-2-3-instinct-TF.png` (TF)<br>`puma-future-z-2-3-instinct-IN.png` (IN)<br>`puma-future-z-2-3-instinct-FG-AG.png` (FG/AG) |
| Puma Future Z 1.4 Fastest (`puma-future-z-1-4-fastest`) | FG | `store/products/puma-future-z-1-4-fastest-1.jpg` | `puma-future-z-1-4-fastest-AG.png` (AG)<br>`puma-future-z-1-4-fastest-TF.png` (TF)<br>`puma-future-z-1-4-fastest-IN.png` (IN)<br>`puma-future-z-1-4-fastest-FG-AG.png` (FG/AG) |
| Puma Future Ultimate Pursuit (`puma-future-ultimate-pursuit`) | FG | `store/products/puma-future-ultimate-pursuit-1.jpg` | `puma-future-ultimate-pursuit-AG.png` (AG)<br>`puma-future-ultimate-pursuit-TF.png` (TF)<br>`puma-future-ultimate-pursuit-IN.png` (IN)<br>`puma-future-ultimate-pursuit-FG-AG.png` (FG/AG) |
| Puma Future 8 Ultimate Hot Pursuit (`puma-future-8-ultimate-hot-pursuit`) | FG | `store/products/puma-future-8-ultimate-hot-pursuit-1.jpg` | `puma-future-8-ultimate-hot-pursuit-AG.png` (AG)<br>`puma-future-8-ultimate-hot-pursuit-TF.png` (TF)<br>`puma-future-8-ultimate-hot-pursuit-IN.png` (IN)<br>`puma-future-8-ultimate-hot-pursuit-FG-AG.png` (FG/AG) |
| Puma King Ultimate Forever Faster (`puma-king-ultimate-forever-faster`) | FG | `store/products/puma-king-ultimate-forever-faster-1.jpg` | `puma-king-ultimate-forever-faster-AG.png` (AG)<br>`puma-king-ultimate-forever-faster-TF.png` (TF)<br>`puma-king-ultimate-forever-faster-IN.png` (IN)<br>`puma-king-ultimate-forever-faster-FG-AG.png` (FG/AG) |
| Puma One 1 Illuminate (`puma-one-1-illuminate`) | AG | `store/products/puma-one-1-illuminate-1.jpg` | `puma-one-1-illuminate-FG.png` (FG)<br>`puma-one-1-illuminate-TF.png` (TF)<br>`puma-one-1-illuminate-IN.png` (IN)<br>`puma-one-1-illuminate-FG-AG.png` (FG/AG) |
| Puma evoSPEED 1.4 Electric Blue (`puma-evospeed-1-4-electric-blue`) | FG | `store/products/puma-evospeed-1-4-electric-blue-1.jpg` | `puma-evospeed-1-4-electric-blue-AG.png` (AG)<br>`puma-evospeed-1-4-electric-blue-TF.png` (TF)<br>`puma-evospeed-1-4-electric-blue-IN.png` (IN)<br>`puma-evospeed-1-4-electric-blue-FG-AG.png` (FG/AG) |

## Integración actual

Las cuatro variantes alternativas de cada modelo ya están recortadas a PNG individuales y asociadas en `catalog/products.json`; el registro interno conserva la procedencia ilustrativa. Ejecuta `python manage.py seed_catalog` para actualizar la base de datos local y crear las tallas de demostración. La interfaz muestra las cinco opciones y cambia galería y tallas al seleccionarlas. El stock sigue siendo simulado y el sitio declara que no realiza ventas ni despachos reales.

### Referencias oficiales

- [Ayuda de Gemini: generar y editar imágenes, cargar referencias, pedir fondo transparente y límites](https://support.google.com/gemini/answer/14286560?hl=es).
- [Ayuda de Gemini: límites de uso y disponibilidad por plan](https://support.google.com/gemini/answer/16275805?hl=es).
- [Guía de adidas para tipos de suela](https://www.adidas.com/us/blog/594963-how-to-buy-soccer-cleats-fit-features-field-surface).
- [Guía de Nike para elegir la superficie](https://www.nike.com/soccer/shoe-guide).
