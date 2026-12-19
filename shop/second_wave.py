"""Model references supplied with the second image collection.

Sources describe the model or its family. The four supplied outsole images
are illustrative and do not establish that the brand sold each combination.
"""

F50 = 'https://www.adidas.com/us/blog/594963-how-to-buy-soccer-cleats-fit-features-field-surface'
NEMEZIZ = 'https://www.soccerbible.com/performance/football-boots/2017/05/adidas-football-launches-nemeziz/'
CRAZYFAST = 'https://news.adidas.com/football/adidas-launches-x-crazyfast---engineered-to-unlock-speed-in-all-moments-of-the-game/s/e2ec418f-83f1-493e-a19e-522b5b542c7e'
HYPER = 'https://www.footyheadlines.com/2018/12/say-goodbye-here-is-the-full-history-all-colorways-of-the-nike-hypervenom-football-boot-ever.html'
SUPER4 = 'https://www.footyheadlines.com/2014/03/nike-mercurial-superfly-iv-2014-boot.html'
SUPER5 = 'https://www.footyheadlines.com/2015/12/next-gen-nike-mercurial-superfly-2016-2017-boots.html'
FUTUREZ = 'https://about.puma.com/en/newsroom/news/puma-and-neymar-jr-invite-you-world-future-z'
FUTURE13 = 'https://about.puma.com/en/newsroom/news/play-wild-and-unleash-your-inner-animal-future-z-13-instinct-edition'
FUTURE = 'https://about.puma.com/en/newsroom/news/find-your-flow-neymar-jr-creativity-pack'

COLOR_NOTE = ('La referencia describe la familia del modelo. El color y la edición proceden '
              'del nombre de la imagen suministrada y requieren confirmación independiente.')
SURFACE_NOTE = ('Las imágenes de suela son ilustrativas. Confirma con el fabricante '
                'si esta edición se comercializó con cada suela.')


def model(slug, name, series, edition, year, color, summary, technologies, source, note=COLOR_NOTE):
    return {
        'slug': slug, 'name': name, 'series': series, 'edition': edition,
        'year': year, 'color': color, 'description_es': summary,
        'technologies': technologies.split(), 'source_url': source, 'research_note': note,
    }


SECOND_WAVE = [
    model('adidas-f50-adizero-messi-2015-teal-orange',
          'Adidas F50 adizero Messi · Mirosar10', 'F50 adizero', 'Messi Mirosar10', 2014,
          'Verde azulado / Naranja',
          'Mirosar10 es la edición de la F50 adizero inspirada en Rosario, la ciudad natal de Messi. '
          'Su cubierta ligera y la placa Speedtraxion se orientan a las aceleraciones sobre césped firme.',
          'hybridtouch dribbletex speedtraxion sprintframe',
          'https://www.soccerbible.com/performance/football-boots/2015/03/retrospect-adidas-f50-messi-collection/',
          'La edición Mirosar10 se presentó en 2014 para la temporada 2014/15. Las suelas de la ficha son ilustrativas.'),
    model('adidas-f50-messi-2024-black-red-silver',
          'Adidas F50 Elite Laceless · Negro / Rojo / Plata', 'F50 Elite', 'Laceless', 2024,
          'Negro / Rojo / Plata',
          'La F50 Elite Laceless combina una cubierta Fibertouch sin cordones con la textura Sprintweb. '
          'La placa Sprintframe 360 se diseñó para acelerar y cambiar de dirección sobre césped firme.',
          'fibertouch sprintweb primeknit sprintframe360',
          'https://www.adidas.co.uk/f50-elite-laceless-firm-ground-boots/IE1215.html',
          'La referencia adidas corresponde a la versión laceless FG. Las otras suelas de la ficha son ilustrativas.'),
    model('adidas-f50-messi-2024-purple-volt',
          'Adidas F50 · Morado / Volt', 'F50', 'Morado / Volt', 2024, 'Morado / Volt',
          'La F50 de 2024 combina una cubierta ligera con textura de contacto y una placa orientada a la velocidad. '
          'El color morado con detalles fluorescentes recuerda a la colección Fast Reborn.',
          'fibertouch sprintweb sprintframe360',
          'https://www.adidas.com.au/f50-elite-fast-reborn-firm-ground-boots/IF4257.html'),
    model('adidas-f50-triunfo-dorado-2024-gold-black',
          'Adidas F50 Messi · Triunfo Dorado', 'F50 Messi', 'Triunfo Dorado', 2024,
          'Dorado / Blanco / Negro',
          'Triunfo Dorado es la F50 de Messi presentada para la Copa América de 2024. '
          'Su cubierta HybridTouch y la lengüeta envolvente acompañan una placa Sprintframe 360.',
          'hybridtouch burrito sprintframe360',
          'https://www.footyheadlines.com/2023/12/adidas-f50-2024-messi-gold.html',
          'La edición está documentada en FG. Las demás suelas de esta ficha son ilustrativas.'),
    model('adidas-messi-15-1-2015-black-red-lime',
          'Adidas Messi 15.1 · Negro / Rojo / Lima', 'Messi 15.1', 'Negro / Rojo / Lima', 2015,
          'Negro / Rojo / Verde lima',
          'Messi 15.1 combina una cubierta MessiTOUCH con una jaula exterior de sujeción. '
          'Su estructura messiFRAME busca estabilidad al cambiar de ritmo.',
          'messitouch messiframe',
          'https://www.footyheadlines.com/2015/03/adidas-messi-15-1-2015-2016-boots.html'),
    model('adidas-nemeziz-17-1-messi-2017-black-gold-red',
          'Adidas Nemeziz Messi 17.1 · Negro / Oro / Rojo', 'Nemeziz 17.1', 'Messi', 2017,
          'Negro / Dorado / Rojo',
          'La Nemeziz 17.1 con cordones utiliza bandas inspiradas en el vendaje deportivo. '
          'Agilitybandage y Torsiontapes acompañan los movimientos laterales del pie.',
          'agilitybandage torsiontapes torsionframe', NEMEZIZ),
    model('adidas-nemeziz-17-1-messi-2017-navy-teal-volt',
          'Adidas Nemeziz Messi 17.1 · Azul / Turquesa / Volt', 'Nemeziz 17.1', 'Messi', 2017,
          'Azul marino / Turquesa / Verde fluorescente',
          'Esta Nemeziz 17.1 pertenece a la línea de ajuste por bandas que utilizó Messi en 2017. '
          'Las cintas de torsión y la placa de la familia acompañan los apoyos laterales.',
          'agilitybandage torsiontapes torsionframe',
          'https://www.soccerbible.com/boot-spotting/2017/08/leo-messi-trains-in-signature-ocean-storm-nemeziz/'),
    model('adidas-x-crazyfast-1-2023-white-lime-black',
          'Adidas X Crazyfast.1 · Blanco / Lima / Negro', 'X Crazyfast', 'Crazyrush', 2023,
          'Blanco / Verde lima / Negro',
          'X Crazyfast.1 es la versión con cordones de la línea de velocidad de 2023. '
          'La cubierta Aeropacity Speedskin y el soporte Aerocage se combinan con una placa Speedframe.',
          'aeropacity aerocage aeroplate', CRAZYFAST,
          'Las tecnologías se describen para la familia X Crazyfast. Las imágenes de suela son ilustrativas.'),
    model('adidas-x-crazyfast-messi-1-2023-white-gold-blue',
          'Adidas X Crazyfast.1 Messi · Las Estrellas', 'X Crazyfast', 'Messi Las Estrellas', 2023,
          'Blanco / Dorado / Azul',
          'Las Estrellas es la edición de Messi de la X Crazyfast. La construcción ligera y la placa '
          'de velocidad pertenecen a la familia X Crazyfast de 2023.',
          'aeropacity aerocage aeroplate',
          'https://backoffice.soccerbible.com/performance/football-boots/2023/09/adidas-launch-the-x-crazyfast-messi-las-estrellas/',
          'La referencia corresponde a la edición de Messi. Las suelas alternativas son ilustrativas.'),
    model('adidas-x-speedportal-1-messi-2022-gold-white',
          'Adidas X Speedportal.1 Messi · Leyenda', 'X Speedportal', 'Leyenda', 2022,
          'Dorado / Blanco / Azul',
          'Leyenda celebra a Messi en la X Speedportal.1. El tejido Primeknit envuelve el pie y '
          'la placa Speedframe con inserto de carbono se diseñó para acelerar con apoyo.',
          'primeknit speedframe carbonheel',
          'https://www.adidas.com/us/x-speedportal-leyenda.1-firm-ground-soccer-cleats/HP9138.html',
          'La referencia oficial corresponde a FG. Las demás suelas se muestran de forma ilustrativa.'),
    model('nike-hypervenom-2-neymar-2015-grey-orange',
          'Nike Hypervenom Phantom II · Gris / Naranja', 'Hypervenom Phantom II', 'Neymar', 2015,
          'Gris / Naranja',
          'Hypervenom Phantom II es la generación de cuello alto de la línea de agilidad. '
          'Combina una cubierta NikeSkin con cuello Dynamic Fit y acabado ACC.',
          'nikeskin flyknit dynamicfit acc flywire', HYPER),
    model('nike-hypervenom-2-neymar-2016-white-black-red',
          'Nike Hypervenom Phantom II · Ousadia Alegria', 'Hypervenom Phantom II', 'Ousadia Alegria', 2016,
          'Blanco / Negro / Rojo',
          'Ousadia Alegria es la edición de Neymar con gráficos blancos y negros y detalles rojos. '
          'La Phantom II combina NikeSkin, un cuello tejido y sujeción Flywire.',
          'nikeskin flyknit dynamicfit acc flywire',
          'https://www.footyheadlines.com/2015/12/nike-hypervenom-phantom-ii-neymar-2016-boots.html',
          'La edición de referencia se documenta en FG. Las demás suelas de la ficha son ilustrativas.'),
    model('nike-hypervenom-neymar-2013-purple-volt',
          'Nike Hypervenom Phantom · Morado / Volt', 'Hypervenom Phantom', 'Neymar', 2013,
          'Morado / Verde fluorescente',
          'La primera Hypervenom Phantom se orientó a la agilidad. Su malla NikeSkin y el acabado '
          'ACC buscaban un contacto cercano con el balón en condiciones secas o húmedas.',
          'nikeskin acc', HYPER),
    model('nike-mercurial-superfly-4-cr7-2014-black-white',
          'Nike Mercurial Superfly IV · Negro / Blanco', 'Mercurial Superfly IV', 'CR7', 2014,
          'Negro / Blanco',
          'La Superfly IV incorpora un cuello Dynamic Fit y una cubierta Flyknit con soporte Flywire. '
          'La placa FG de fibra de carbono se diseñó para la tracción a velocidad.',
          'flyknit nikeskin flywire dynamicfit acc', SUPER4),
    model('nike-mercurial-superfly-4-cr7-2014-red-volt',
          'Nike Mercurial Superfly IV · Rojo / Volt', 'Mercurial Superfly IV', 'CR7', 2014,
          'Rojo / Verde fluorescente',
          'La Superfly IV de cuello alto pertenece a la línea Mercurial de velocidad. '
          'Flyknit, NikeSkin y Flywire combinan ajuste tejido y sujeción en la zona media.',
          'flyknit nikeskin flywire dynamicfit acc', SUPER4),
    model('nike-mercurial-superfly-4-cr7-2015-pink-black',
          'Nike Mercurial Superfly IV · Rosa / Negro', 'Mercurial Superfly IV', 'CR7', 2015,
          'Rosa / Negro',
          'La Superfly IV combina un cuello tejido con una cubierta delgada para el contacto con el balón. '
          'En FG, su placa de referencia utiliza fibra de carbono.',
          'flyknit nikeskin flywire dynamicfit acc', SUPER4),
    model('nike-mercurial-superfly-5-cr7-2016-red-black-volt',
          'Nike Mercurial Superfly V · Rojo / Negro / Volt', 'Mercurial Superfly V', 'CR7', 2016,
          'Rojo / Negro / Verde fluorescente',
          'La Superfly V emplea una cubierta Flyknit con estrías de contacto y un cuello Dynamic Fit. '
          'Su placa FG de referencia usa una estructura ligera orientada a la aceleración.',
          'flyknit flywire dynamicfit speedribs acc', SUPER5),
    model('nike-mercurial-superfly-5-cr7-2017-silver-gold',
          'Nike Mercurial Superfly V · Quinto Triunfo', 'Mercurial Superfly V', 'CR7 Quinto Triunfo', 2017,
          'Plata / Dorado',
          'Quinto Triunfo celebra el quinto Balón de Oro de Cristiano Ronaldo. '
          'La Superfly V mantiene el cuello Flyknit y las estrías de contacto de la generación.',
          'flyknit flywire dynamicfit speedribs acc',
          'https://www.footyheadlines.com/2017/12/nike-mercurial-superfly-cristiano-ronaldo-quinto-triunfo-2017-ballon-dor-boots.html',
          'La edición de referencia se documenta en FG. Las suelas alternativas son ilustrativas.'),
    model('nike-mercurial-superfly-5-cr7-2017-silver-orange',
          'Nike Mercurial Superfly V · Forged for Greatness', 'Mercurial Superfly V', 'CR7 Forged for Greatness', 2017,
          'Gris plata / Naranja',
          'Forged for Greatness es el capítulo 4 de la colección CR7. '
          'Su cubierta Flyknit con estrías y el cuello Dynamic Fit corresponden a la Superfly V.',
          'flyknit flywire dynamicfit speedribs acc',
          'https://www.footyheadlines.com/2016/11/nike-mercurial-superfly-cristiano-ronaldo-chapter-4-boots.html',
          'La edición se documenta en FG. Las suelas alternativas son ilustrativas.'),
    model('nike-mercurial-superfly-9-cr7-2023-silver-pink',
          'Nike Mercurial Superfly 9 · Plata / Rosa', 'Mercurial Superfly 9', 'CR7', 2023,
          'Plata / Rosa / Negro',
          'La Superfly 9 pertenece a la generación Air Zoom Mercurial. En la versión Elite de referencia, '
          'Vaporposite+ y Speed Cage sujetan el pie sobre una placa con Zoom Air articulado.',
          'vaporposite speedcage zoomair',
          'https://about.nike.com/en/newsroom/releases/nike-air-zoom-mercurial-official-images-release-date'),
    model('puma-future-1-3-neymar-2022-camo-orange',
          'Puma Future Z 1.3 · Camuflaje / Naranja', 'Future Z 1.3', 'Neymar', 2022,
          'Blanco / Negro / Naranja',
          'Future Z 1.3 amplía la banda FUZIONFIT+ hasta el cuello. Las zonas de textura del antepié '
          'ayudan al contacto con el balón y la placa Dynamic Motion System acompaña los giros.',
          'fuzionplus creatorzones dynamicmotion', FUTURE13),
    model('puma-future-1-3-neymar-2022-orange-black',
          'Puma Future Z 1.3 · Naranja / Negro', 'Future Z 1.3', 'Neymar', 2022,
          'Naranja / Negro',
          'Future Z 1.3 incorpora una banda FUZIONFIT+ de ajuste adaptable. '
          'Las Advanced Creator Zones texturizadas se concentran en el contacto con el balón.',
          'fuzionplus creatorzones dynamicmotion', FUTURE13),
    model('puma-future-7-neymar-2024-blue-gold',
          'Puma Future 7 Neymar · BNA', 'Future 7', 'Neymar BNA', 2024,
          'Azul / Dorado / Verde',
          'La Future 7 BNA combina FUZIONFIT360 con refuerzos PWRPRINT y PWRTAPE. '
          'La textura 3D y la placa Dynamic Motion System acompañan los movimientos multidireccionales.',
          'fuzion360 pwr griptexture dynamicmotion',
          'https://about.puma.com/en/newsroom/product-and-brand-news/2024/11-09-2024-brazilian-natural-abilties-introducing-neymar-jr',
          'La edición BNA está documentada por PUMA. Las suelas alternativas son ilustrativas.'),
    model('puma-future-njr78-2023-white-gold',
          'Puma Future NJR78', 'Future', 'NJR78', 2023, 'Blanco / Dorado',
          'NJR78 es una edición limitada de Future con diez iconos dibujados por Neymar. '
          'La colección homenajea los 78 goles del jugador con Brasil.',
          'fuzion360 pwr dynamicmotion',
          'https://about.puma.com/en/newsroom/news/puma-and-neymar-jr-gift-njr78-future-boots-78-people-who-have-helped-him-break',
          'La fuente confirma la edición y su diseño. Las tecnologías corresponden a la familia Future de esa generación.'),
    model('puma-future-ultimate-neymar-2023-black-grey',
          'Puma Future Ultimate Neymar · Negro / Gris', 'Future Ultimate', 'Neymar', 2023,
          'Negro / Gris',
          'Future Ultimate utiliza una cubierta de doble malla FUZIONFIT360 con refuerzos PWRTAPE. '
          'La placa de doble densidad combina estabilidad en el talón y flexibilidad en el antepié.',
          'fuzion360 pwr dynamicmotion', FUTURE),
    model('puma-future-ultimate-neymar-2023-white-red',
          'Puma Future Ultimate Neymar · Blanco / Rojo', 'Future Ultimate', 'Neymar', 2023,
          'Blanco / Rojo',
          'La Future Ultimate de esta generación combina doble malla adaptable con bandas PWRTAPE. '
          'Su placa Dual-Density Motion System emplea materiales de distinta flexibilidad.',
          'fuzion360 pwr dynamicmotion', FUTURE),
    model('puma-future-z-1-1-neymar-2020-black-white',
          'Puma Future Z 1.1 Neymar · Negro / Blanco', 'Future Z 1.1', 'Neymar', 2021,
          'Negro / Blanco',
          'Future Z 1.1 utiliza una banda de compresión FUZIONFIT+ en el mediopié. '
          'La cubierta GripControl Pro y la placa Dynamic Motion System se orientan al control y los giros.',
          'fuzionplus gripcontrol dynamicmotion', FUTUREZ,
          'La familia se presentó en enero de 2021. El año del archivo de referencia es 2020. Las suelas son ilustrativas.'),
    model('puma-future-z-1-1-neymar-2020-white-volt',
          'Puma Future Z 1.1 Neymar · Blanco / Volt', 'Future Z 1.1', 'Neymar', 2021,
          'Blanco / Verde fluorescente',
          'La Future Z 1.1 combina una banda FUZIONFIT+ con una cubierta de tacto texturizado. '
          'Su placa Dynamic Motion System busca apoyo en movimientos laterales.',
          'fuzionplus gripcontrol dynamicmotion', FUTUREZ,
          'La familia se presentó en enero de 2021. El año del archivo de referencia es 2020. Las suelas son ilustrativas.'),
    model('puma-future-z-1-1-neymar-2021-white-multicolor',
          'Puma Future Z 1.1 Neymar · Blanco / Multicolor', 'Future Z 1.1', 'Neymar', 2021,
          'Blanco / Multicolor',
          'Future Z 1.1 NJR incluye una banda de compresión FUZIONFIT+ y una cubierta con GripControl Pro. '
          'La colección NJR Brazil incorporó gráficos inspirados en Brasil.',
          'fuzionplus gripcontrol dynamicmotion',
          'https://about.puma.com/en/newsroom/news/puma-drops-new-njr-brazil-collection'),
    model('puma-future-z-1-3-neymar-2022-black-red',
          'Puma Future Z 1.3 · Batman', 'Future Z 1.3', 'Batman', 2022,
          'Negro / Rojo',
          'La edición Batman de la Future Z 1.3 combina FUZIONFIT+ con zonas de contacto texturizadas. '
          'Su placa Dynamic Motion System se diseñó para movimientos en varias direcciones.',
          'fuzionplus creatorzones dynamicmotion',
          'https://www.prodirectsport.com/products/puma-future-z-13-batman-fg-puma-black-high-risk-red-mens-boots-273429/',
          'La referencia comercial corresponde a FG. Las demás suelas de la ficha son ilustrativas.'),
]
