"""Homepage campaigns in display order. Prices and links come from the catalog."""

CAMPAIGNS = (
    {
        'slug': 'nike-hypervenom-2-neymar-2016-white-black-red',
        'art': 'hypervenom', 'title': 'Nike Hypervenom Phantom II',
        'edition': 'Ousadia Alegria', 'action': 'Conocer Hypervenom',
    },
    {
        'slug': 'adidas-f50-messi-2024-black-red-silver',
        'art': 'f50', 'title': 'Adidas F50 Elite Laceless',
        'edition': 'Core Black · Iron Metallic', 'action': 'Conocer F50',
    },
    {
        'slug': 'puma-future-z-1-3-neymar-2022-black-red',
        'art': 'future', 'title': 'Puma Future Z 1.3',
        'edition': 'Batman', 'action': 'Conocer Puma Future',
    },
)


def home_campaigns(products):
    selected = {product.slug: product for product in products.filter(
        slug__in=[campaign['slug'] for campaign in CAMPAIGNS])}
    return [
        {
            **campaign, 'product': selected[campaign['slug']],
            'desktop': f"store/campaigns/{campaign['art']}-desktop.webp",
            'mobile': f"store/campaigns/{campaign['art']}-mobile.webp",
        }
        for campaign in CAMPAIGNS if campaign['slug'] in selected
    ]
