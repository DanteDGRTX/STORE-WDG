from django.db import migrations


# Only replace the original seeded values. Keep edits made in administration.
CHANGES = {
    'adidas-f50-messi-2024-black-red-silver': {
        'name': ('Adidas F50 Messi · Negro / Rojo / Plata', 'Adidas F50 Elite Laceless · Negro / Rojo / Plata'),
        'series': ('F50 Messi', 'F50 Elite'),
        'edition': ('Negro / Rojo / Plata', 'Laceless'),
        'description': (
            'La F50 Messi recupera la línea de velocidad de adidas con una cubierta suave y una lengüeta envolvente. '
            'La placa Sprintframe 360 de la versión de referencia favorece el apoyo en aceleraciones y giros.',
            'La F50 Elite Laceless combina una cubierta Fibertouch sin cordones con la textura Sprintweb. '
            'La placa Sprintframe 360 se diseñó para acelerar y cambiar de dirección sobre césped firme.',
        ),
        'features': (['HybridTouch', 'Lengüeta Burrito', 'Sprintframe 360'],
                     ['Fibertouch', 'Sprintweb', 'Primeknit', 'Sprintframe 360']),
        'source_url': ('https://www.adidas.com/us/blog/594963-how-to-buy-soccer-cleats-fit-features-field-surface',
                       'https://www.adidas.co.uk/f50-elite-laceless-firm-ground-boots/IE1215.html'),
    },
    'nike-hypervenom-2-neymar-2016-white-black-red': {
        'name': ('Nike Hypervenom Phantom II · Blanco / Negro / Rojo', 'Nike Hypervenom Phantom II · Ousadia Alegria'),
        'edition': ('Neymar', 'Ousadia Alegria'),
        'description': (
            'La Phantom II combina una cubierta de malla con NikeSkin y un cuello tejido. '
            'Flywire ayuda a sujetar el mediopié al ajustar los cordones.',
            'Ousadia Alegria es la edición de Neymar con gráficos blancos y negros y detalles rojos. '
            'La Phantom II combina NikeSkin, un cuello tejido y sujeción Flywire.',
        ),
        'source_url': ('https://www.footyheadlines.com/2016/09/white-nike-hypervenom-phantom-ii-neymar-jordan-2016-2017-boots.html',
                       'https://www.footyheadlines.com/2015/12/nike-hypervenom-phantom-ii-neymar-2016-boots.html'),
    },
    'puma-future-z-1-3-neymar-2022-black-red': {
        'name': ('Puma Future Z 1.3 Neymar · Negro / Rojo', 'Puma Future Z 1.3 · Batman'),
        'edition': ('Neymar', 'Batman'),
        'description': (
            'Future Z 1.3 combina la banda adaptable FUZIONFIT+ con zonas de contacto texturizadas. '
            'La placa Dynamic Motion System de referencia se diseñó para movimientos en varias direcciones.',
            'La edición Batman de la Future Z 1.3 combina FUZIONFIT+ con zonas de contacto texturizadas. '
            'Su placa Dynamic Motion System se diseñó para movimientos en varias direcciones.',
        ),
        'source_url': ('https://about.puma.com/en/newsroom/news/play-wild-and-unleash-your-inner-animal-future-z-13-instinct-edition',
                       'https://www.prodirectsport.com/products/puma-future-z-13-batman-fg-puma-black-high-risk-red-mens-boots-273429/'),
    },
}


def update_models(apps, reverse=False):
    Product = apps.get_model('shop', 'Product')
    ProductSurface = apps.get_model('shop', 'ProductSurface')
    for slug, fields in CHANGES.items():
        for field, values in fields.items():
            old, new = values[::-1] if reverse else values
            Product.objects.filter(slug=slug, **{field: old}).update(**{field: new})
            if field == 'source_url':
                ProductSurface.objects.filter(product__slug=slug, source_url=old).update(source_url=new)


def forward(apps, schema_editor):
    update_models(apps)


def backward(apps, schema_editor):
    update_models(apps, reverse=True)


class Migration(migrations.Migration):
    dependencies = [('shop', '0005_surface_variants')]
    operations = [migrations.RunPython(forward, backward)]
