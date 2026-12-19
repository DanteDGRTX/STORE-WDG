"""Editorial notes on the reference models in the demonstration catalog.

Technology descriptions concern the reference model or its named family.
Alternative outsole configurations in the store are illustrative.
"""

TECHNOLOGIES = {
    'hybridtouch': ('HybridTouch', 'Cubierta sintética flexible diseñada para un contacto suave con el balón.'),
    'dribbletex': ('Dribbletex', 'Textura de relieve en el empeine para el contacto durante la conducción.'),
    'speedtraxion': ('Speedtraxion', 'Distribución de tacos orientada a la aceleración en césped firme.'),
    'sprintframe': ('Sprintframe', 'Estructura de la placa y el talón diseñada para aportar estabilidad al impulso.'),
    'sprintframe360': ('Sprintframe 360', 'Placa con tacos de distintas formas para apoyar aceleraciones y cambios de dirección.'),
    'fibertouch': ('Fibertouch', 'Material sintético ligero moldeado para sujetar el pie.'),
    'sprintweb': ('Sprintweb', 'Relieve tridimensional en las zonas de contacto con el balón.'),
    'burrito': ('Lengüeta Burrito', 'Lengüeta envolvente que facilita el ajuste alrededor del pie.'),
    'messitouch': ('MessiTOUCH', 'Cubierta sintética texturizada de la línea Messi 15.1.'),
    'messiframe': ('messiFRAME', 'Jaula exterior de soporte diseñada para sujetar el pie durante movimientos rápidos.'),
    'aeropacity': ('Aeropacity Speedskin', 'Cubierta ligera de una sola capa diseñada para combinar tacto y transpirabilidad.'),
    'aerocage': ('Aerocage', 'Estructura de apoyo alrededor del mediopié en la familia X Crazyfast.'),
    'aeroplate': ('Aeroplate', 'Inserto de la placa Speedframe de X Crazyfast diseñado para el impulso.'),
    'primeknit': ('Primeknit', 'Tejido adaptable de punto utilizado en el ajuste de la cubierta o el cuello.'),
    'speedframe': ('Speedframe', 'Placa ligera diseñada para acompañar la aceleración.'),
    'carbonheel': ('Carbon heel lock', 'Refuerzo de carbono que ayuda a sujetar el talón en X Speedportal.'),
    'vaporposite': ('Vaporposite+', 'Cubierta con malla de textura de agarre y revestimiento tejido para el contacto.'),
    'speedcage': ('Speed Cage', 'Estructura de soporte que sujeta el pie durante aceleraciones y giros.'),
    'zoomair': ('Zoom Air', 'Unidad de aire articulada integrada en la placa de la Mercurial Elite de referencia.'),
    'fuzionplus': ('FUZIONFIT+', 'Banda de compresión adaptable que ayuda a sujetar el mediopié.'),
    'gripcontrol': ('GripControl Pro', 'Acabado texturizado de la cubierta orientado al contacto con el balón.'),
    'griptexture': ('Textura 3D', 'Relieve de la cubierta diseñado para mejorar el contacto con el balón.'),
    'creatorzones': ('Advanced Creator Zones', 'Zonas de textura diferenciada en el antepié para el control del balón.'),
    'flyknit': ('Flyknit', 'Tejido de punto que combina sujeción y flexibilidad en la parte superior.'),
    'flyknit360': ('Flyknit 360', 'Construcción tejida que envuelve el pie para un ajuste continuo.'),
    'nikeskin': ('NikeSkin', 'Capa fina sobre la parte superior que ayuda a mantener un contacto cercano con el balón.'),
    'flywire': ('Flywire', 'Fibras de soporte integradas en el ajuste de los cordones.'),
    'dynamicfit': ('Dynamic Fit', 'Cuello tejido que rodea el tobillo y mantiene una sensación de ajuste continuo.'),
    'acc': ('ACC', 'Acabado All Conditions Control diseñado para conservar el tacto del balón en distintas condiciones.'),
    'chevron': ('Tacos Chevron', 'Tacos angulares orientados para favorecer el impulso y la tracción.'),
    'anatomic': ('Placa anatómica', 'Placa perfilada siguiendo la forma del pie para apoyar los cambios de dirección.'),
    'split': ('Placa dividida', 'La separación entre zonas de la placa busca reducir material y permitir flexión.'),
    'aerowtrac': ('Nike Aerowtrac', 'Zona de tracción del antepié diseñada para apoyos y cambios de dirección.'),
    'speedribs': ('Relieve del empeine', 'Las estrías de la cubierta modifican la textura en el contacto con el balón.'),
    'agilitybandage': ('Agilitybandage', 'Estructura de bandas inspirada en el vendaje que envuelve el pie.'),
    'torsiontapes': ('Torsiontapes', 'Bandas orientadas para acompañar la torsión y sujetar el pie.'),
    'duallock': ('Dual Lock', 'Construcción del cuello y la lengüeta que contribuye a la sujeción.'),
    'torsionframe': ('Torsion Frame', 'Placa con nervaduras de torsión para dar apoyo durante el impulso.'),
    'agilityknit': ('Agilityknit 2.0', 'Tejido interconectado que aporta flexibilidad y tacto directo.'),
    'tensiontape': ('Tension Tape', 'Cintas tejidas que se adaptan al pie y aportan soporte en movimientos multidireccionales.'),
    'torsionsystem': ('Torsion System', 'Sistema de placa dividido que acompaña los movimientos de torsión del pie.'),
    'matryx': ('MATRYXEVO', 'Material textil ligero diseñado para combinar soporte y resistencia.'),
    'speedunit': ('SpeedUnit', 'Placa ligera de PEBAX orientada a la tracción durante la aceleración.'),
    'speedtrack': ('SpeedTrack', 'Zona central reforzada de la placa, con un antepié más flexible.'),
    'ultraweave': ('ULTRAWEAVE', 'Tejido ligero de elasticidad multidireccional en la parte superior.'),
    'speedplate': ('SPEEDPLATE', 'Placa de doble densidad diseñada para tracción e impulso.'),
    'speedsystem': ('SPEEDSYSTEM', 'Sistema de placa, refuerzo del talón y tacos diseñado para la aceleración.'),
    'pwr': ('PWRTAPE', 'Refuerzos localizados en el empeine para sujetar el pie durante los cambios de dirección.'),
    'nanogrip': ('NanoGrip', 'Plantilla con textura de agarre para reducir el deslizamiento interno.'),
    'fuzion': ('FUZIONFIT', 'Construcción adaptable que combina elasticidad y ajuste alrededor del mediopié.'),
    'fuzion360': ('FUZIONFIT360', 'Tejido elástico y refuerzos que envuelven el pie para apoyar los giros.'),
    'fuzion3': ('FUZIONFIT³', 'Tejido elástico con relieves 3D y refuerzos para adaptarse al pie.'),
    'dynamicmotion': ('Dynamic Motion System', 'Placa que combina soporte en el talón y flexibilidad en el antepié.'),
    'kbetter': ('K-BETTER', 'Material sintético sin base animal diseñado para un tacto suave y resistencia al estiramiento.'),
    'evoknit': ('evoKNIT', 'Cuello de punto adaptable que envuelve el tobillo.'),
    'kleather': ('K-Leather', 'Cuero suave aplicado en zonas de contacto con el balón.'),
    'rapidsprint': ('RAPIDSPRINT', 'Placa ligera con talón externo y disposición de tacos para apoyar los giros.'),
    'synthetic': ('Cubierta sintética', 'Material ligero y flexible con una superficie texturada para el contacto con el balón.'),
    'heelpad': ('Acolchado del talón', 'El acolchado interior aporta comodidad en la zona del talón.'),
}

PLATE_TECHNOLOGIES = {
    'speedtraxion', 'sprintframe', 'sprintframe360', 'aeroplate', 'speedframe', 'zoomair',
    'chevron', 'anatomic', 'split', 'aerowtrac', 'torsionframe', 'torsionsystem',
    'speedunit', 'speedtrack', 'speedplate', 'speedsystem', 'dynamicmotion', 'rapidsprint',
}


def entry(summary, technologies, source, note=''):
    return {
        'summary': summary,
        'technologies': technologies.split(),
        'source': source,
        'note': note,
    }


MODEL_DETAILS = {
    'nike-mercurial-cr7-savage-beauty': entry(
        'Edición CR7 Savage Beauty de la Superfly IV, con cuello alto y diseño inspirado en la lava.',
        'flyknit nikeskin flywire dynamicfit',
        'https://www.footpack.fr/27765-shooting-nike-mercurial-superfly-cr7-savage-beauty'),
    'nike-mercurial-cr7-natural-diamond': entry(
        'La Superfly IV CR7 Natural Diamond combina el diseño de diamante con el ajuste alto de la familia.',
        'nikeskin flywire dynamicfit',
        'https://www.footpack.fr/31861-nike-lance-le-chapitre-2-de-la-mercurial-superfly-de-cr7'),
    'nike-mercurial-cr7-discovery': entry(
        'Discovery pertenece a la colección CR7 y utiliza la silueta Superfly V con cuello alto.',
        'flyknit flywire dynamicfit speedribs',
        'https://www.footyheadlines.com/2017/09/just-two-chapters-left-nike-mercurial-superfly-chapter-detailed-summary.html'),
    'nike-mercurial-cr7-forged-for-greatness': entry(
        'Forged for Greatness lleva el acabado metálico de la colección CR7 a la Superfly V.',
        'flyknit flywire dynamicfit speedribs',
        'https://marcadegol.com/2017/04/nike-mercurial-superfly-v-cr7-forged-for-greatness/'),
    'nike-mercurial-cr7-born-leader': entry(
        'Born Leader es el sexto capítulo de CR7 sobre la Superfly 360, con cuello tejido y placa de tracción.',
        'flyknit360 dynamicfit acc chevron',
        'https://www.footyheadlines.com/2017/10/nike-mercurial-superfly-vi-cristiano-ronaldo-chapter-6-2018-boots.html'),
    'nike-mercurial-neymar-written-in-the-stars': entry(
        'La Superfly V Written in the Stars presenta la edición NJR en la silueta de cuello alto.',
        'flyknit flywire dynamicfit',
        'https://www.footpack.fr/92435-focus-collection-nike-mercurial-neymar-written-in-the-stars/'),
    'nike-mercurial-neymar-puro-fenomeno': entry(
        'Puro Fenômeno recupera los colores del Mercurial de 1998 en la silueta baja Vapor XI.',
        'synthetic speedribs anatomic chevron',
        'https://www.soccercleats101.com/2018/02/01/up-close-nike-mercurial-vapor-njr-puro-fenomeno/'),
    'nike-mercurial-neymar-meu-jogo': entry(
        'Meu Jogo es la edición NJR de la Vapor 12, con ajuste tejido de perfil bajo.',
        'flyknit360 split chevron',
        'https://www.footpack.fr/100164-nike-mercurial-vapor-12-neymar-meu-jogo'),
    'nike-mercurial-neymar-silencio': entry(
        'Silêncio identifica la Vapor XII NJR, con textura tejida y silueta baja.',
        'flyknit360 split chevron',
        'https://www.futbolemotion.com/en/blogs/the-black-boot/silence-in-the-room.-nike-mercurial-vapor-xii-njr-silencio'),
    'nike-mercurial-neymar-jogo-prismatico': entry(
        'Jogo Prismático combina la Vapor 13 Elite con la gráfica de Neymar Jr.',
        'flyknit360 aerowtrac split',
        'https://www.nike.com.br/chuteira-nike-mercurial-vapor-13-elite-neymar-campo-005846.html'),
    'adidas-nemeziz-17-1-dust-storm': entry(
        'Nemeziz 17.1 Dust Storm utiliza una construcción de bandas y una placa con apoyo torsional.',
        'agilitybandage torsiontapes torsionframe',
        'https://www.footyheadlines.com/2016/12/all-new-adidas-nemeziz-2017-dust-storm-boots.html'),
    'adidas-nemeziz-17-plus-dust-storm': entry(
        'Nemeziz 17+ 360 Agility Dust Storm incorpora la construcción sin cordones de la línea 17+.',
        'agilitybandage torsiontapes duallock torsionframe',
        'https://www.soccerbible.com/performance/football-boots/2017/05/adidas-football-launches-nemeziz/'),
    'adidas-nemeziz-messi-17-1-cold-blooded': entry(
        'Cold Blooded identifica la edición Messi de la Nemeziz 17.1, con cubierta de bandas.',
        'agilitybandage torsiontapes torsionframe',
        'https://www.footyheadlines.com/2017/12/outstanding-adidas-messi-2018-cold-blooded-boots.html'),
    'adidas-nemeziz-18-1-energy-mode': entry(
        'Energy Mode presenta la Nemeziz 18.1 con cordones y estructura de bandas para el ajuste.',
        'agilitybandage torsiontapes torsionframe',
        'https://www.adidas.com.au/nemeziz-18.1-firm-ground-boots/DB2078.html'),
    'adidas-nemeziz-18-plus-team-mode': entry(
        'Team Mode es la edición 18+ sin cordones de la familia Nemeziz.',
        'agilityknit agilitybandage torsiontapes duallock',
        'https://backoffice.soccerbible.com/performance/football-boots/2018/07/adidas-launch-the-nemeziz-18plus-team-mode/'),
    'adidas-nemeziz-19-1-hard-wired': entry(
        'Hard Wired corresponde a la Nemeziz 19.1 con cordones y una placa de perfil bajo.',
        'tensiontape torsionsystem',
        'https://www.futbolemotion.com/en/blogs/the-black-boot/meet-the-nemeziz-19-range'),
    'adidas-nemeziz-19-plus-mutator': entry(
        'Mutator es la edición 19+ sin cordones de la generación Nemeziz 19.',
        'tensiontape torsionsystem',
        'https://www.futbolemotion.com/en/blogs/straight-from-the-oven/the-adidas-mutator-pack'),
    'adidas-nemeziz-19-1-mutator': entry(
        'Mutator presenta la Nemeziz 19.1 con cordones y una estructura orientada a la agilidad.',
        'tensiontape torsionsystem',
        'https://www.futbolemotion.com/en/blogs/the-black-boot/meet-the-nemeziz-19-range'),
    'adidas-nemeziz-plus-precision-to-blur': entry(
        'Precision to Blur identifica una edición de la última etapa de la familia Nemeziz.',
        'tensiontape torsionsystem',
        'https://www.footyheadlines.com/2020/10/outstanding-adidas-nemeziz-precision-to-blur-boots.html',
        'La denominación y la construcción varían según la versión. Comprueba la referencia exacta antes de comprar.'),
    'adidas-nemeziz-1-superlative': entry(
        'Superlative Pack reúne los colores de esta Nemeziz.1 de perfil bajo y con cordones.',
        'tensiontape torsionsystem',
        'https://www.footyheadlines.com/2020/12/adidas-nemeziz-superlative-pack-2021.html'),
    'puma-ultra-1-2-spectra': entry(
        'ULTRA 1.2 Spectra pertenece a la línea de velocidad de PUMA.',
        'matryx speedunit',
        'https://about.puma.com/en/newsroom/news/change-game-new-puma-ultra'),
    'puma-ultra-ultimate-energy': entry(
        'ULTRA Ultimate Energy combina una cubierta ligera con una placa orientada a la aceleración.',
        'ultraweave pwr speedplate nanogrip',
        'https://my.puma.com/my/en/pd/ultra-ultimate-energy-fg%2Fag-football-boots-unisex/107540'),
    'puma-ultra-6-ultimate-untamed': entry(
        'ULTRA 6 Ultimate Untamed utiliza una estructura ligera con refuerzos para la aceleración.',
        'speedsystem pwr nanogrip',
        'https://mediahub.puma.com/articles/fuel-your-fast-with-the-new-ultra-6-as-part-of-the-untamed-pack'),
    'puma-future-z-2-3-instinct': entry(
        'FUTURE Z 2.3 Instinct utiliza una cubierta sintética adaptable con ajuste en el mediopié.',
        'fuzion synthetic',
        'https://www.unisportstore.com/football-boots/future-z-23-mg/229340/',
        'La referencia consultada corresponde a una suela MG. Las opciones del catálogo son ilustrativas.'),
    'puma-future-z-1-4-fastest': entry(
        'FUTURE Z 1.4 Fastest combina una banda de compresión con una cubierta flexible.',
        'fuzion synthetic',
        'https://www.fourfourtwo.com/reviews/puma-future-z-14-boot-review-is-this-the-best-value-football-boot-out-there'),
    'puma-future-ultimate-pursuit': entry(
        'FUTURE Ultimate Pursuit está orientada a cambios de ritmo y desplazamientos laterales.',
        'fuzion360 pwr dynamicmotion nanogrip',
        'https://uk.puma.com/uk/en/pd/future-ultimate-fg-ag-football-boots/107355'),
    'puma-future-8-ultimate-hot-pursuit': entry(
        'FUTURE 8 Ultimate Hot Pursuit combina una cubierta adaptable con relieves de contacto.',
        'fuzion3 pwr dynamicmotion',
        'https://mediahub.puma.com/articles/turn-up-the-heat-with-the-hot-pursuit-pack'),
    'puma-king-ultimate-forever-faster': entry(
        'KING Ultimate Forever Faster prioriza el tacto y el control con una cubierta sintética.',
        'kbetter nanogrip',
        'https://uk.puma.com/uk/en/pd/king-ultimate-fg-ag-football-boots/107097'),
    'puma-one-1-illuminate': entry(
        'PUMA ONE 1 Illuminate combina zonas de contacto de cuero con un cuello tejido.',
        'kleather evoknit rapidsprint',
        'https://www.soccerbible.com/performance/football-boots/2018/05/puma-launch-the-one-191-illuminate-pack/amp/'),
    'puma-evospeed-1-4-electric-blue': entry(
        'evoSPEED 1.4 Electric Blue pertenece a la línea ligera de velocidad de PUMA.',
        'heelpad speedtrack',
        'https://soccercleats101.com/2016/01/04/what-is-new-with-the-puma-evospeed-1-4/',
        'La familia 1.4 tuvo versiones sintéticas y de cuero. Confirma el material de esta edición.'),
}


from .second_wave import SECOND_WAVE

MODEL_DETAILS.update({
    item['slug']: entry(item['description_es'], ' '.join(item['technologies']),
                        item['source_url'], item['research_note'])
    for item in SECOND_WAVE
})


def model_details(slug):
    detail = MODEL_DETAILS.get(slug)
    if not detail:
        return None
    return {
        **detail,
        'technologies': [TECHNOLOGIES[key] for key in detail['technologies']],
        'upper_technologies': [TECHNOLOGIES[key] for key in detail['technologies'] if key not in PLATE_TECHNOLOGIES],
        'plate_technologies': [TECHNOLOGIES[key] for key in detail['technologies'] if key in PLATE_TECHNOLOGIES],
    }
