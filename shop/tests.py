import json,uuid
from decimal import Decimal
from types import SimpleNamespace
import pyotp
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password,check_password
from django.db import IntegrityError,transaction
from django.test import TestCase,Client,override_settings
from django.urls import reverse
from django.core.management import call_command
from .models import *
from .services import *

@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],SECURE_SSL_REDIRECT=False)
class StoreTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cfg=StoreConfig.current()
        cls.supplier=Supplier.objects.create(name='Proveedor demo')
        cls.product=Product.objects.create(name='Modelo de prueba',slug='modelo-prueba',brand='adidas',description='Producto demo',full_price=250,cost_price=200,supplier=cls.supplier,images=[])
        cls.variant=Variant.objects.create(product=cls.product,size=42,color='Blanco',quantity=10)
        cls.alice=User.objects.create_user('alice@example.invalid','Contrasena-Segura-2026!',first_name='Alice')
        cls.bob=User.objects.create_user('bob@example.invalid','Contrasena-Segura-2026!',first_name='Bob')
        cls.staff=User.objects.create_superuser('admin@example.invalid','Contrasena-Segura-2026!',first_name='Admin')
    def test_related_models_are_filtered_without_changing_selection(self):
        others={}
        for brand in ('adidas','nike','puma'):
            others[brand]=Product.objects.create(name=f'Otro modelo {brand}',slug=f'otro-{brand}',brand=brand,description='Referencia de prueba',full_price=250,cost_price=200,supplier=self.supplier,images=[])
        Product.objects.create(name='No publicado',slug='no-publicado',brand='nike',description='Borrador',full_price=250,cost_price=200,supplier=self.supplier,images=[],active=False)
        url=reverse('product',args=[self.product.slug])
        for query,expected in [({},[others['adidas']]),({'marca':'nike'},[others['nike']]),({'marca':'puma'},[others['puma']]),({'marca':'todas'},list(others.values())),({'marca':'invalida'},[others['adidas']])]:
            with self.subTest(query=query):
                response=self.client.get(url,query)
                self.assertEqual(response.status_code,200)
                self.assertEqual(response.context['product'],self.product)
                self.assertCountEqual(list(response.context['related']),expected)
                self.assertContains(response,'Filtrar otros modelos por marca')
                self.assertContains(response,'id="selected-product-name"')
                self.assertNotContains(response,'No publicado')
    def req(self,user=None): return SimpleNamespace(user=user or self.alice,session={})
    def make_order(self,plan='flexible',quantity=1,user=None,nonce=None):
        user=user or self.alice
        CartItem.objects.update_or_create(user=user,variant=self.variant,defaults={'quantity':quantity})
        return create_order(self.req(user),plan,{'recipient':'Prueba','street':'Direccion ficticia'},nonce or uuid.uuid4())
    def payment(self,order,**kw):
        return simulate_payment(order.pk,order.user,kw.pop('nonce',uuid.uuid4()),kw.pop('method','card'),kw.pop('outcome','approved'),**kw)
    def login(self,user=None): self.client.force_login(user or self.alice,backend='django.contrib.auth.backends.ModelBackend')
    def test_pdf_payment_example_and_rounding(self):
        q=plans(Decimal('250'))
        self.assertEqual([(p['total'],p['advance'],p['balance']) for p in q],[(Decimal('270'),Decimal('54'),Decimal('216')),(Decimal('260'),Decimal('130'),Decimal('130')),(Decimal('250'),Decimal('250'),Decimal(0))])
    def test_checkout_totals_equal_order_lines_for_fractional_prices(self):
        self.product.full_price=Decimal('199.99');self.product.cost_price=100;self.product.save()
        order=self.make_order(quantity=3)
        self.assertEqual(order.total,sum(x.total for x in order.items.all())+order.shipping)
        self.assertEqual(order.advance,money(order.total*Decimal('.2')))
    def test_checkout_is_idempotent(self):
        nonce=uuid.uuid4();first=self.make_order(nonce=nonce)
        second=create_order(self.req(), 'full',{},nonce)
        self.assertEqual(first.pk,second.pk);self.assertEqual(Order.objects.count(),1)
    def test_customer_price_payload_cannot_change_server_price(self):
        self.login();CartItem.objects.create(user=self.alice,variant=self.variant,quantity=1)
        self.client.get('/checkout/');nonce=self.client.session['checkout_nonce']
        r=self.client.post('/checkout/',{'nonce':nonce,'plan':'full','recipient':'Persona Demo','phone':'999888777','department':'Arequipa','city':'Arequipa','district':'Cayma','street':'Direccion ficticia','reference':'','accept':'on','total':'0.01','advance':'0.01'})
        self.assertEqual(r.status_code,302);self.assertEqual(Order.objects.get().total,250)
    def test_declined_payment_does_not_reserve_stock_or_capital(self):
        order=self.make_order();order,p=self.payment(order,outcome='declined')
        self.variant.refresh_from_db();self.assertEqual(self.variant.quantity,10)
        self.assertEqual(order.status,'payment');self.assertEqual(order.paid,0);self.assertEqual(order.capital_committed,0)
    def test_approved_payment_reserves_stock_and_records_advance(self):
        order,p=self.payment(self.make_order())
        self.variant.refresh_from_db();self.assertEqual(self.variant.quantity,9)
        self.assertEqual(order.paid,54);self.assertEqual(order.balance,216);self.assertEqual(order.capital_committed,146);self.assertTrue(p.simulated)
    def test_payment_nonce_prevents_double_payment(self):
        order=self.make_order();nonce=uuid.uuid4();self.payment(order,nonce=nonce);order,p=self.payment(order,nonce=nonce)
        self.assertEqual(order.paid,54);self.assertEqual(Payment.objects.count(),1)
    def test_forged_payment_method_is_rejected(self):
        with self.assertRaises(ValidationError): self.payment(self.make_order(),method='real-stripe')
        self.assertEqual(Payment.objects.count(),0)
    def test_payment_real_flag_cannot_be_saved(self):
        order=self.make_order()
        with self.assertRaises(IntegrityError),transaction.atomic():
            Payment.objects.create(order=order,nonce=uuid.uuid4(),amount=1,status='approved',method='card',simulated=False)
    def test_capital_limit_blocks_financed_order_without_side_effects(self):
        self.cfg.capital_limit=100;self.cfg.save();order=self.make_order()
        with self.assertRaises(ValidationError): self.payment(order)
        self.variant.refresh_from_db();self.assertEqual(self.variant.quantity,10);self.assertEqual(Payment.objects.count(),0)
    def test_full_payment_requires_no_financed_capital(self):
        self.cfg.capital_limit=0;self.cfg.save()
        order,p=self.payment(self.make_order(plan='full'))
        self.assertEqual(order.capital_committed,0);self.assertEqual(order.balance,0)
    def test_daily_limit_counts_cancelled_paid_orders(self):
        self.cfg.daily_order_limit=1;self.cfg.save()
        order,p=self.payment(self.make_order());change_status(order.pk,self.alice,'cancelled')
        with self.assertRaises(ValidationError): self.payment(self.make_order())
    def test_cancel_refunds_simulation_and_restores_stock_once(self):
        order,p=self.payment(self.make_order());order=change_status(order.pk,self.alice,'cancelled')
        self.variant.refresh_from_db();p.refresh_from_db()
        self.assertEqual(self.variant.quantity,10);self.assertEqual(p.status,'refunded');self.assertEqual(order.balance,0)
        with self.assertRaises(ValidationError): change_status(order.pk,self.alice,'cancelled')
    def test_stock_checked_again_at_payment(self):
        order=self.make_order(quantity=2);self.variant.quantity=1;self.variant.save()
        with self.assertRaises(ValidationError): self.payment(order)
        self.assertEqual(Payment.objects.count(),0)
    def test_supplier_review_blocks_checkout(self):
        self.product.needs_review=True;self.product.save()
        with self.assertRaises(ValidationError): self.make_order()
    def test_customer_cannot_read_or_pay_another_order(self):
        order=self.make_order(user=self.bob);self.login()
        self.assertEqual(self.client.get(reverse('order',args=[order.pk])).status_code,404)
        self.assertEqual(self.client.post(reverse('pay',args=[order.pk]),{'nonce':str(uuid.uuid4()),'outcome':'approved','method':'card'}).status_code,404)
        self.assertEqual(self.client.post(reverse('cancel',args=[order.pk])).status_code,404)
    def test_customer_cannot_change_order_as_staff(self):
        order=self.make_order();self.login()
        self.assertEqual(self.client.get(reverse('staff_order',args=[order.pk])).status_code,404)
        self.assertEqual(self.client.get('/gestion/').status_code,404)
    def test_admin_requires_second_factor(self):
        self.login(self.staff)
        r=self.client.get('/gestion/');self.assertRedirects(r,'/cuenta/verificacion/',fetch_redirect_response=False)
        r=self.client.get('/administracion/');self.assertRedirects(r,'/cuenta/verificacion/',fetch_redirect_response=False)
    def test_staff_otp_setup_and_replay_block(self):
        self.login(self.staff);self.client.get('/cuenta/verificacion/');secret=self.client.session['staff_setup_secret']
        code=pyotp.TOTP(secret).now();self.assertEqual(self.client.post('/cuenta/verificacion/',{'code':code}).status_code,302)
        self.assertEqual(self.client.get('/gestion/').status_code,200)
        s=self.client.session;s.pop('staff_otp_user');s.save()
        r=self.client.post('/cuenta/verificacion/',{'code':code});self.assertEqual(r.status_code,200);self.assertNotIn('staff_otp_user',self.client.session)
    def test_delivery_requires_paid_balance_and_valid_tracking(self):
        order,p=self.payment(self.make_order());change_status(order.pk,self.staff,'verified')
        order.supplier_reference='DEMO-1';order.save(update_fields=['supplier_reference'])
        change_status(order.pk,self.staff,'purchased');change_status(order.pk,self.staff,'shipped',tracking={'carrier':'Demo','tracking_code':'DEMO-123'})
        with self.assertRaises(ValidationError): change_status(order.pk,self.staff,'delivered')
        self.payment(order,balance=True);order=change_status(order.pk,self.staff,'delivered');self.assertEqual(order.status,'delivered')
    def test_invalid_transition_cannot_skip_verification(self):
        order,p=self.payment(self.make_order())
        with self.assertRaises(ValidationError): change_status(order.pk,self.staff,'shipped',tracking={'carrier':'Demo','tracking_code':'1'})
    def test_reviews_require_delivered_purchase(self):
        self.login();r=self.client.post(reverse('review',args=[self.product.pk]),{'rating':5,'comment':'Opinion de prueba'})
        self.assertEqual(r.status_code,302);self.assertEqual(Review.objects.count(),0)
    def test_csrf_is_required_for_cart_and_payment(self):
        c=Client(enforce_csrf_checks=True);c.force_login(self.alice,backend='django.contrib.auth.backends.ModelBackend')
        self.assertEqual(c.post('/carrito/agregar/',{'variant':self.variant.pk}).status_code,403)
        self.assertEqual(c.post('/cuenta/salir/').status_code,403)
    def test_login_redirect_blocks_external_host(self):
        r=self.client.post('/cuenta/ingresar/?next=https://evil.invalid',{'username':'alice@example.invalid','password':'Contrasena-Segura-2026!'})
        self.assertEqual(r.status_code,302);self.assertEqual(r['Location'],'/cuenta/')
    def test_emails_are_case_insensitive_for_login_and_uniqueness(self):
        r=self.client.post('/cuenta/ingresar/',{'username':'ALICE@EXAMPLE.INVALID','password':'Contrasena-Segura-2026!'})
        self.assertEqual(r.status_code,302)
        with self.assertRaises(IntegrityError),transaction.atomic(): User.objects.create_user('ALICE@example.invalid','different-strong-password')
    def test_recovery_code_is_single_use_and_password_validated(self):
        code='private-recovery-token';self.alice.recovery_hash=make_password(code);self.alice.save()
        data={'email':self.alice.email,'code':code,'password1':'Una-Nueva-Clave-2026!','password2':'Una-Nueva-Clave-2026!'}
        self.assertEqual(self.client.post('/cuenta/recuperar/',data).status_code,302)
        self.alice.refresh_from_db();self.assertTrue(self.alice.check_password(data['password1']));self.assertEqual(self.alice.recovery_hash,'')
        self.assertEqual(self.client.post('/cuenta/recuperar/',data).status_code,200)
    def test_unavailable_cart_item_can_be_removed(self):
        CartItem.objects.create(user=self.alice,variant=self.variant,quantity=1)
        self.variant.available=False;self.variant.save();add_cart(self.req(),self.variant,0,replace=True)
        self.assertEqual(CartItem.objects.count(),0)
    def test_invalid_price_filters_are_safe(self):
        for price in ['NaN','Infinity','-Infinity','garbage','1e999999']:
            self.assertEqual(self.client.get('/productos/',{'min':price}).status_code,200)
    def test_security_headers_and_private_cache_policy(self):
        r=self.client.get('/');self.assertIn("frame-ancestors 'none'",r['Content-Security-Policy']);self.assertEqual(r['X-Frame-Options'],'DENY')
        self.login();self.assertIn('no-store',self.client.get('/cuenta/')['Cache-Control'])
    def test_full_admin_pages_render_after_otp(self):
        self.login(self.staff);s=self.client.session;s['staff_otp_user']=str(self.staff.pk);s.save()
        for url in ['/gestion/','/administracion/shop/product/','/administracion/shop/user/add/','/gestion/importar/']:
            self.assertEqual(self.client.get(url).status_code,200,url)
    def test_product_json_schema_is_validated_before_publication(self):
        self.product.images={'store/products/x.jpg':'not-a-list'}
        with self.assertRaises(ValidationError): self.product.full_clean()
        self.product.images=[];self.product.features=['ok',{'bad':'object'}]
        with self.assertRaises(ValidationError): self.product.full_clean()
    def test_incomplete_admin_product_returns_validation_not_type_error(self):
        p=Product(name='Incomplete',slug='incomplete',brand='nike',supplier=self.supplier,full_price=None,cost_price=None)
        with self.assertRaises(ValidationError): p.full_clean()

@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],SECURE_SSL_REDIRECT=False)
class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls): call_command('seed_catalog',verbosity=0)
    def test_catalog_renders_ninety_transparent_cutouts(self):
        from PIL import Image
        from django.conf import settings
        from django.templatetags.static import static
        manifest=json.loads((settings.BASE_DIR/'catalog/cutouts.json').read_text(encoding='utf-8'))
        images={item['source']:item['cutout'] for item in manifest['images']}
        sources={source for product in Product.objects.all() for source in product.images}
        self.assertEqual(len(manifest['images']),90)
        self.assertEqual(set(images),sources)
        for product in Product.objects.all():
            self.assertEqual(product.photo,static(images[product.images[0]]))
            self.assertEqual(product.gallery,[static(images[source]) for source in product.images])
        for source,cutout in images.items():
            with self.subTest(source=source):
                with Image.open(settings.BASE_DIR/'static'/cutout) as image:
                    self.assertEqual(image.format,'PNG')
                    self.assertIn('A',image.getbands())
                    alpha=image.getchannel('A')
                    self.assertEqual(alpha.getextrema()[0],0)
                    self.assertGreaterEqual(alpha.getextrema()[1],250)
                    self.assertGreater(alpha.histogram()[0]/(image.width*image.height),0.03)
                    for point in [(0,0),(image.width-1,0),(0,image.height-1),(image.width-1,image.height-1)]:
                        self.assertLessEqual(alpha.getpixel(point),2)
    def test_thirty_models_and_ninety_existing_product_images(self):
        from django.conf import settings
        self.assertEqual(Product.objects.count(),30)
        for brand in ['nike','adidas','puma']: self.assertEqual(Product.objects.filter(brand=brand).count(),10)
        self.assertEqual(sum(len(p.images) for p in Product.objects.all()),90)
        for p in Product.objects.all():
            self.assertEqual(len(p.images),3)
            for name in p.images: self.assertTrue((settings.BASE_DIR/'static'/name).is_file())
    def test_filters_and_pagination_match_brand(self):
        r=self.client.get('/productos/',{'marca':'nike'});self.assertEqual(r.context['page'].paginator.count,10)
        self.assertTrue(all(p.brand=='nike' for p in r.context['page']))
        self.assertEqual(self.client.get('/productos/').context['page'].paginator.num_pages,3)
    def test_all_product_pages_render(self):
        for p in Product.objects.all(): self.assertEqual(self.client.get(reverse('product',args=[p.slug])).status_code,200,p.slug)

from unittest import skipUnless
from django.db import connection,connections
from django.test import TransactionTestCase
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
@skipUnless(connection.vendor=='postgresql','Las pruebas de bloqueo requieren PostgreSQL')
@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],SECURE_SSL_REDIRECT=False)
class PostgreSQLConcurrencyTests(TransactionTestCase):
    def setUp(self):
        cfg=StoreConfig.current();cfg.daily_order_limit=100;cfg.save()
        supplier=Supplier.objects.create(name='Demo concurrencia')
        p=Product.objects.create(name='Ultima unidad',slug='ultima-unidad',brand='nike',description='Prueba',full_price=250,cost_price=200,supplier=supplier)
        self.variant=Variant.objects.create(product=p,size=42,quantity=1)
        self.users=[User.objects.create_user(f'concurrent-{n}@example.invalid','Clave-de-prueba!') for n in range(2)]
    def new_order(self,user):
        CartItem.objects.create(user=user,variant=self.variant,quantity=1)
        return create_order(SimpleNamespace(user=user,session={}),'full',{},uuid.uuid4())
    def test_last_unit_cannot_be_paid_twice(self):
        orders=[self.new_order(u) for u in self.users]; barrier=Barrier(2)
        def pay(index):
            try:
                barrier.wait(timeout=10)
                simulate_payment(orders[index].pk,self.users[index],uuid.uuid4(),'card','approved')
                return 'approved'
            except ValidationError: return 'blocked'
            finally: connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool: result=list(pool.map(pay,[0,1]))
        self.assertCountEqual(result,['approved','blocked']);self.variant.refresh_from_db()
        self.assertEqual(self.variant.quantity,0);self.assertEqual(Payment.objects.count(),1)
    def test_same_payment_nonce_is_idempotent_under_concurrency(self):
        order=self.new_order(self.users[0]); nonce=uuid.uuid4();barrier=Barrier(2)
        def pay(_):
            try:
                barrier.wait(timeout=10)
                _,p=simulate_payment(order.pk,self.users[0],nonce,'card','approved');return p.pk
            finally: connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool: result=list(pool.map(pay,[0,1]))
        self.assertEqual(result[0],result[1]);self.assertEqual(Payment.objects.count(),1)
        order.refresh_from_db();self.assertEqual(order.paid,250)
