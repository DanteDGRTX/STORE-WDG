import uuid
from decimal import Decimal, ROUND_HALF_UP
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from .catalog_media import catalog_image_url
from .surfaces import SURFACE_CHOICES

def money(value): return Decimal(value).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
class UserManager(BaseUserManager):
    def create_user(self,email,password=None,**extra):
        u=self.model(email=email.strip().lower(),**extra); u.set_password(password); u.save(using=self._db); return u
    def create_superuser(self,email,password=None,**extra):
        extra.update(is_staff=True,is_superuser=True,is_active=True); return self.create_user(email,password,**extra)
class User(AbstractUser):
    username=None
    email=models.EmailField(unique=True)
    recovery_hash=models.CharField(max_length=255,blank=True)
    otp_secret=models.CharField(max_length=64,blank=True)
    otp_last_counter=models.BigIntegerField(default=-1)
    USERNAME_FIELD='email'
    REQUIRED_FIELDS=['first_name']
    objects=UserManager()
    class Meta: constraints=[models.UniqueConstraint(Lower('email'),name='email_case_insensitive')]
    def save(self,*a,**kw): self.email=self.email.strip().lower(); return super().save(*a,**kw)

class StoreConfig(models.Model):
    name=models.CharField(max_length=100,default='Zapatillas Willyam Store')
    contact_email=models.EmailField(blank=True)
    contact_phone=models.CharField(max_length=20,blank=True)
    capital_limit=models.DecimalField(max_digits=12,decimal_places=2,default=5000,validators=[MinValueValidator(0)])
    daily_order_limit=models.PositiveIntegerField(default=3,validators=[MinValueValidator(1),MaxValueValidator(1000)])
    open_order_limit=models.PositiveIntegerField(default=30,validators=[MinValueValidator(1),MaxValueValidator(1000)])
    flexible_markup=models.DecimalField(max_digits=5,decimal_places=2,default=8,validators=[MinValueValidator(0),MaxValueValidator(100)])
    preferred_markup=models.DecimalField(max_digits=5,decimal_places=2,default=4,validators=[MinValueValidator(0),MaxValueValidator(100)])
    shipping_cost=models.DecimalField(max_digits=8,decimal_places=2,default=0,validators=[MinValueValidator(0)])
    lead_days_min=models.PositiveSmallIntegerField(default=7)
    lead_days_max=models.PositiveSmallIntegerField(default=21)
    accepting_orders=models.BooleanField(default=True)
    @classmethod
    def current(cls): return cls.objects.get_or_create(pk=1)[0]
    def save(self,*a,**kw): self.pk=1; return super().save(*a,**kw)
    def clean(self):
        if self.lead_days_max is not None and self.lead_days_min is not None and self.lead_days_max<self.lead_days_min: raise ValidationError('El plazo maximo debe superar al minimo.')
        if self.preferred_markup is not None and self.flexible_markup is not None and self.preferred_markup>self.flexible_markup: raise ValidationError('El recargo preferente no puede superar al flexible.')
    def __str__(self): return self.name
class Supplier(models.Model):
    name=models.CharField(max_length=100)
    website=models.URLField(blank=True)
    active=models.BooleanField(default=True)
    notes=models.TextField(blank=True)
    def __str__(self): return self.name
class Product(models.Model):
    BRANDS=[('nike','Nike'),('adidas','Adidas'),('puma','Puma')]
    brand=models.CharField(max_length=10,choices=BRANDS)
    slug=models.SlugField(unique=True,max_length=150)
    name=models.CharField(max_length=200)
    series=models.CharField(max_length=80,blank=True)
    edition=models.CharField(max_length=100,blank=True)
    year=models.PositiveSmallIntegerField(null=True,blank=True)
    color=models.CharField(max_length=150,blank=True)
    surface=models.CharField(max_length=5,choices=SURFACE_CHOICES,default='FG')
    description=models.TextField()
    features=models.JSONField(default=list)
    images=models.JSONField(default=list)
    full_price=models.DecimalField(max_digits=10,decimal_places=2,validators=[MinValueValidator(Decimal('.01'))])
    cost_price=models.DecimalField(max_digits=10,decimal_places=2,validators=[MinValueValidator(0)])
    logistics_cost=models.DecimalField(max_digits=8,decimal_places=2,default=0,validators=[MinValueValidator(0)])
    tax_reserve=models.DecimalField(max_digits=8,decimal_places=2,default=0,validators=[MinValueValidator(0)])
    payment_fee=models.DecimalField(max_digits=8,decimal_places=2,default=0,validators=[MinValueValidator(0)])
    operating_cost=models.DecimalField(max_digits=8,decimal_places=2,default=0,validators=[MinValueValidator(0)])
    supplier=models.ForeignKey(Supplier,on_delete=models.PROTECT)
    source_url=models.URLField(blank=True,max_length=1500)
    active=models.BooleanField(default=True)
    featured=models.BooleanField(default=False)
    needs_review=models.BooleanField(default=False)
    last_checked=models.DateTimeField(null=True,blank=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=['brand','name']
        constraints=[models.CheckConstraint(condition=models.Q(brand__in=['nike','adidas','puma']),name='three_brands_only'),models.CheckConstraint(condition=models.Q(full_price__gt=0,cost_price__gte=0),name='positive_prices')]
    def clean(self):
        if self.active and Product.objects.filter(active=True).exclude(pk=self.pk).count()>=60: raise ValidationError('Máximo 60 productos activos.')
        if self.active and self.full_price is not None and self.landed_cost>self.full_price: raise ValidationError('El precio completo no cubre todos los costos.')
        if not isinstance(self.images,list) or len(self.images)>12: raise ValidationError('Las imagenes deben ser una lista de hasta12rutas.')
        if not isinstance(self.features,list) or len(self.features)>12 or any(not isinstance(v,str) or not 1<=len(v)<=150 for v in self.features): raise ValidationError('Las caracteristicas deben ser una lista de textos breves.')
        for path in self.images:
            if not isinstance(path,str) or not path.startswith('store/products/') or '..' in path or '\\' in path: raise ValidationError('Ruta de imagen no permitida.')
    @property
    def photo(self):
        photo=self.photos.first()
        return photo.image.url if photo else (catalog_image_url(self.images[0]) if self.images else '')
    @property
    def gallery(self):
        uploads=[x.image.url for x in self.photos.all()]
        return uploads or [catalog_image_url(x) for x in self.images]
    def __str__(self): return self.name
    @property
    def landed_cost(self): return money(sum((Decimal(v or 0) for v in [self.cost_price,self.logistics_cost,self.tax_reserve,self.payment_fee,self.operating_cost]),Decimal(0)))
    @property
    def estimated_net_margin(self): return money(self.full_price-self.landed_cost)
def upload_path(instance,name):
    from pathlib import Path
    return 'products/'+uuid.uuid4().hex+Path(name).suffix.lower()
class ProductPhoto(models.Model):
    product=models.ForeignKey(Product,related_name='photos',on_delete=models.CASCADE)
    image=models.ImageField(upload_to=upload_path)
    alt=models.CharField(max_length=200)
    def clean(self):
        if self.image and self.image.size>5*1024*1024: raise ValidationError('La imagen supera5MB.')
        if self.image:
            from PIL import Image
            try:
                f=Image.open(self.image)
                if f.format not in ('JPEG','PNG','WEBP') or f.width*f.height>20_000_000: raise ValueError()
                f.verify(); self.image.seek(0)
            except Exception: raise ValidationError('Usa una imagen PNG,JPEG o WebP valida.')

class ProductSurface(models.Model):
    product=models.ForeignKey(Product,related_name='surface_variants',on_delete=models.CASCADE)
    code=models.CharField(max_length=5,choices=SURFACE_CHOICES)
    images=models.JSONField(default=list)
    source_url=models.URLField(blank=True,max_length=1500)
    generated=models.BooleanField(default=False)
    class Meta:
        ordering=['code']
        constraints=[models.UniqueConstraint(fields=['product','code'],name='unique_product_surface')]
    def clean(self):
        if not isinstance(self.images,list) or len(self.images)>12:
            raise ValidationError('Las imágenes de suela deben ser una lista de hasta 12 rutas.')
        for path in self.images:
            if not isinstance(path,str) or not path.startswith(('store/products/','store/cutouts/','store/surface-variants/')) or '..' in path or '\\' in path:
                raise ValidationError('Ruta de imagen de suela no permitida.')
    @property
    def gallery(self):
        if self.code==self.product.surface:
            product_gallery=self.product.gallery
            if product_gallery:
                return product_gallery
        if self.images:
            return [catalog_image_url(path) for path in self.images]
        return []
    @property
    def label(self):
        return dict(SURFACE_CHOICES).get(self.code,self.code)
    def __str__(self): return f'{self.product.name} · {self.code}'

class Variant(models.Model):
    product=models.ForeignKey(Product,related_name='variants',on_delete=models.CASCADE)
    size=models.PositiveSmallIntegerField(validators=[MinValueValidator(30),MaxValueValidator(50)])
    color=models.CharField(max_length=150,blank=True)
    surface=models.CharField(max_length=5,choices=SURFACE_CHOICES,default='FG')
    available=models.BooleanField(default=True)
    quantity=models.PositiveIntegerField(default=5)
    class Meta:
        ordering=['size']
        constraints=[models.UniqueConstraint(fields=['product','size','color','surface'],name='unique_variant_surface')]
    @property
    def surface_option(self):
        cached=getattr(self.product,'_prefetched_objects_cache',{}).get('surface_variants')
        if cached is not None:
            return next((option for option in cached if option.code==self.surface),None)
        return self.product.surface_variants.filter(code=self.surface).first()
    @property
    def photo(self):
        option=self.surface_option
        gallery=option.gallery if option else []
        return gallery[0] if gallery else self.product.photo
    def __str__(self): return f'{self.product.name} / EU{self.size}'
class Favorite(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    class Meta: constraints=[models.UniqueConstraint(fields=['user','product'],name='unique_favorite')]
class CartItem(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    variant=models.ForeignKey(Variant,on_delete=models.CASCADE)
    quantity=models.PositiveSmallIntegerField(default=1,validators=[MinValueValidator(1),MaxValueValidator(10)])
    class Meta: constraints=[models.UniqueConstraint(fields=['user','variant'],name='unique_cart_item')]
class Address(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    recipient=models.CharField(max_length=100)
    phone=models.CharField(max_length=20)
    department=models.CharField(max_length=60)
    city=models.CharField(max_length=60)
    district=models.CharField(max_length=60)
    street=models.CharField(max_length=200)
    reference=models.CharField(max_length=200,blank=True)
    def __str__(self): return f'{self.recipient}: {self.street}, {self.district}'
class Order(models.Model):
    STATUS=[('payment','Pago pendiente'),('review','En revision'),('verified','Verificado'),('purchased','Comprado al proveedor'),('shipped','En transito'),('delivered','Entregado'),('incident','Con incidencia'),('cancelled','Cancelado')]
    PLANS=[('flexible','Flexible ·20%'),('preferred','Preferente ·50%'),('full','Completo ·100%')]
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='orders')
    nonce=models.UUIDField(default=uuid.uuid4,unique=True,editable=False)
    status=models.CharField(max_length=20,choices=STATUS,default='payment')
    plan=models.CharField(max_length=15,choices=PLANS)
    subtotal=models.DecimalField(max_digits=12,decimal_places=2)
    shipping=models.DecimalField(max_digits=10,decimal_places=2)
    total=models.DecimalField(max_digits=12,decimal_places=2)
    advance=models.DecimalField(max_digits=12,decimal_places=2)
    paid=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    cost=models.DecimalField(max_digits=12,decimal_places=2)
    acquisition_cost=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    capital_committed=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    address=models.JSONField()
    stock_reserved=models.BooleanField(default=False)
    created_at=models.DateTimeField(default=timezone.now)
    accepted_at=models.DateTimeField(null=True,blank=True,db_index=True)
    carrier=models.CharField(max_length=80,blank=True)
    tracking_code=models.CharField(max_length=100,blank=True)
    tracking_url=models.URLField(blank=True)
    supplier_cost_paid=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    supplier_reference=models.CharField(max_length=120,blank=True)
    class Meta:
        ordering=['-created_at']
        constraints=[models.CheckConstraint(condition=models.Q(paid__gte=0,total__gt=0),name='positive_order'),models.CheckConstraint(condition=models.Q(paid__lte=models.F('total')),name='payment_bounded')]
    @property
    def number(self): return 'ZWS-'+str(self.id).split('-')[0].upper()
    @property
    def balance(self): return Decimal('0.00') if self.status=='cancelled' else money(self.total-self.paid)
    @property
    def margin(self): return money(self.total-self.cost-self.shipping)
    def __str__(self): return self.number
class OrderItem(models.Model):
    order=models.ForeignKey(Order,related_name='items',on_delete=models.CASCADE)
    variant=models.ForeignKey(Variant,on_delete=models.PROTECT)
    name=models.CharField(max_length=200)
    size=models.PositiveSmallIntegerField()
    color=models.CharField(max_length=150)
    quantity=models.PositiveSmallIntegerField()
    unit_price=models.DecimalField(max_digits=10,decimal_places=2)
    total=models.DecimalField(max_digits=12,decimal_places=2)
class Payment(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    order=models.ForeignKey(Order,related_name='payments',on_delete=models.CASCADE)
    nonce=models.UUIDField(unique=True)
    amount=models.DecimalField(max_digits=12,decimal_places=2)
    status=models.CharField(max_length=15,choices=[('approved','Aprobado'),('declined','Rechazado'),('refunded','Devuelto (simulado)')])
    method=models.CharField(max_length=30,choices=[('card','Tarjeta simulada'),('wallet','Billetera simulada'),('transfer','Transferencia simulada')])
    simulated=models.BooleanField(default=True,editable=False)
    created_at=models.DateTimeField(default=timezone.now)
    class Meta: constraints=[models.CheckConstraint(condition=models.Q(simulated=True),name='simulated_payments_only')]
class OrderEvent(models.Model):
    order=models.ForeignKey(Order,related_name='events',on_delete=models.CASCADE)
    status=models.CharField(max_length=20,choices=Order.STATUS)
    message=models.CharField(max_length=500)
    actor=models.ForeignKey(User,null=True,on_delete=models.SET_NULL)
    created_at=models.DateTimeField(default=timezone.now)
    class Meta: ordering=['created_at']
class Incident(models.Model):
    order=models.ForeignKey(Order,related_name='incidents',on_delete=models.CASCADE)
    subject=models.CharField(max_length=100)
    message=models.TextField(max_length=3000)
    response=models.TextField(max_length=3000,blank=True)
    resolved=models.BooleanField(default=False)
    created_at=models.DateTimeField(default=timezone.now)
class Review(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,related_name='reviews',on_delete=models.CASCADE)
    rating=models.PositiveSmallIntegerField(validators=[MinValueValidator(1),MaxValueValidator(5)])
    comment=models.CharField(max_length=1000)
    approved=models.BooleanField(default=True)
    created_at=models.DateTimeField(default=timezone.now)
    class Meta: constraints=[models.UniqueConstraint(fields=['user','product'],name='unique_review')]
class ContactMessage(models.Model):
    name=models.CharField(max_length=100)
    email=models.EmailField()
    message=models.TextField(max_length=3000)
    answered=models.BooleanField(default=False)
    created_at=models.DateTimeField(default=timezone.now)
class RequestCounter(models.Model):
    key=models.CharField(max_length=64,unique=True)
    count=models.PositiveIntegerField(default=0)
    started_at=models.DateTimeField(default=timezone.now)
