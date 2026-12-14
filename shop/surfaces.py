"""Surface types used by professional football footwear in the catalog."""

SURFACE_CHOICES = [
    ('FG', 'FG · césped natural firme'),
    ('AG', 'AG · césped artificial'),
    ('TF', 'TF · turf de césped corto'),
    ('IN', 'IN · cancha lisa / futsal'),
    ('FG/AG', 'FG/AG · césped natural y artificial'),
]

SURFACE_DETAILS = {
    'FG': 'Tacos para césped natural firme.',
    'AG': 'Tacos más cortos para césped artificial.',
    'TF': 'Tacos pequeños de goma para turf de césped corto.',
    'IN': 'Suela plana de goma para futsal y superficies interiores lisas.',
    'FG/AG': 'Placa versátil indicada para césped natural firme y césped artificial.',
}


def surface_details(code):
    return SURFACE_DETAILS.get(code, '')
