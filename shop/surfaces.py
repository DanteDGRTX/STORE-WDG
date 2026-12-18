"""Playing surfaces and general guidance for the catalog."""

SURFACE_CHOICES = [
    ('FG', 'FG · césped natural firme'),
    ('AG', 'AG · césped artificial'),
    ('TF', 'TF · turf de césped corto'),
    ('IN', 'IN · cancha lisa / futsal'),
    ('FG/AG', 'FG/AG · césped natural y artificial'),
]

SURFACE_GUIDES = {
    'FG': {
        'description': 'Tacos para césped natural firme.',
        'use': 'Agarre y apoyo en terreno natural firme, seco o ligeramente húmedo.',
        'construction': 'Placa con tacos moldeados que penetran en la tierra.',
        'fields': 'Canchas de césped natural firme. Evita el pavimento y el césped muy duro.',
    },
    'AG': {
        'description': 'Tacos para césped artificial.',
        'use': 'Distribuye el apoyo y la tracción sobre césped artificial con relleno.',
        'construction': 'Suele usar más tacos y más cortos que una placa FG.',
        'fields': 'Césped artificial de pelo medio o largo, como 3G o 4G, si la pista y el fabricante lo permiten.',
    },
    'TF': {
        'description': 'Tacos pequeños de goma para turf corto.',
        'use': 'Ofrece apoyo en superficies sintéticas cortas y compactas.',
        'construction': 'Suela de goma con numerosos tacos pequeños de perfil bajo.',
        'fields': 'Turf y alfombra de césped artificial corto. Revisa el agarre si la cancha está mojada.',
    },
    'IN': {
        'description': 'Suela plana de goma para futsal y cancha lisa.',
        'use': 'Facilita el contacto y los giros sobre pisos interiores lisos.',
        'construction': 'Suela plana de goma con dibujo de tracción, sin tacos.',
        'fields': 'Canchas interiores de madera o superficie deportiva lisa. Comprueba si el recinto exige goma que no marque.',
    },
    'FG/AG': {
        'description': 'Placa indicada para césped natural firme y artificial.',
        'use': 'Opción mixta para alternar entre terreno natural firme y artificial compatible.',
        'construction': 'Placa con tacos moldeados diseñada y homologada por la marca para ambos terrenos.',
        'fields': 'Césped natural firme o artificial admitido por la marca. No todas las canchas artificiales son iguales.',
    },
}

SURFACE_SOURCES = [
    ('Guía de suelas Nike', 'https://www.nike.com/soccer/shoe-guide'),
    ('Guía de calzado adidas', 'https://www.adidas.com/us/blog/594963-how-to-buy-soccer-cleats-fit-features-field-surface'),
]


def surface_details(code):
    return SURFACE_GUIDES.get(code, {}).get('description', '')


def surface_guide(code):
    return SURFACE_GUIDES.get(code, {})
