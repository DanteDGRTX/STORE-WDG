from django.conf import settings
from .models import StoreConfig,Favorite
from .services import cart_rows
def store_context(request):
    if request.path.startswith('/static/'): return {}
    rows=cart_rows(request)
    return {'store':StoreConfig.current(),'store_domain':settings.STORE_DOMAIN,
            'cart_count':sum(x['quantity'] for x in rows),
            'favorite_ids':set(Favorite.objects.filter(user=request.user).values_list('product_id',flat=True)) if request.user.is_authenticated else set()}
