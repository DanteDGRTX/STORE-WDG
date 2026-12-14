import json
from collections import Counter
from decimal import Decimal
from django.conf import settings
from django.core.management.base import BaseCommand,CommandError
from django.db import transaction
from shop.models import Product,ProductSurface,Variant,Supplier,StoreConfig
class Command(BaseCommand):
    help='Carga los30productos de demostracion sin sobrescribir precios editados ni pedidos.'
    def handle(self,*args,**options):
        data=json.loads((settings.BASE_DIR/'catalog/products.json').read_text(encoding='utf-8'))
        if isinstance(data,dict): data=data.get('products',[])
        if len(data)!=30 or Counter(x['brand'] for x in data)!=Counter({'nike':10,'adidas':10,'puma':10}): raise CommandError('El catalogo debe contener10modelos por marca.')
        supplier,_=Supplier.objects.get_or_create(name='Proveedor de demostracion',defaults={'notes':'Sin afiliacion comercial. Las URL se conservan como referencia del modelo, no como acuerdo de suministro.'})
        StoreConfig.current()
        created_count=0
        with transaction.atomic():
            for x in data:
                for image in x['images']:
                    if not (settings.BASE_DIR/'static'/image).is_file(): raise CommandError('Falta foto: '+image)
                p,created=Product.objects.get_or_create(slug=x['slug'],defaults={'brand':x['brand'],'name':x['name'],'series':x.get('series',''),'edition':x.get('edition',''),'year':x.get('year'),'color':x.get('color',''),'surface':x.get('surface','FG'),'description':x['description_es'],'features':x['features'],'images':x['images'],'full_price':Decimal(x['full_price']),'cost_price':Decimal(x['cost_price']),'source_url':x['source_url'],'supplier':supplier,'featured':x['slug']=='adidas-nemeziz-17-1-dust-storm' or sum(Product.objects.filter(featured=True).values_list('pk',flat=True))==0})
                if created:
                    created_count+=1
                surface_variants=x.get('surface_variants') or [{'code':p.surface,'images':p.images,'source_url':p.source_url}]
                for surface_data in surface_variants:
                    code=surface_data['code']
                    images=surface_data.get('images',p.images)
                    for image in images:
                        if not (settings.BASE_DIR/'static'/image).is_file(): raise CommandError('Falta foto de suela: '+image)
                    ProductSurface.objects.get_or_create(product=p,code=code,defaults={'images':images,'source_url':surface_data.get('source_url',p.source_url),'generated':surface_data.get('generated',False)})
                    for size in surface_data.get('sizes',x.get('sizes',[39,40,41,42,43,44,45])):
                        Variant.objects.get_or_create(product=p,size=int(size),color=x.get('color',''),surface=code,defaults={'quantity':5})
            if created_count:
                Product.objects.update(featured=False)
                for brand,n in [('nike',3),('adidas',3),('puma',2)]:
                    for p in Product.objects.filter(active=True,brand=brand)[:n]: p.featured=True; p.save(update_fields=['featured'])
        self.stdout.write(self.style.SUCCESS(f'Catalogo listo: {Product.objects.count()}productos y {Variant.objects.count()}variantes.'))
