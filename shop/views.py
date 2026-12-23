import base64,csv,io,json,secrets,time,uuid
from decimal import Decimal
from functools import wraps
import pyotp,qrcode,qrcode.image.svg
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login,logout,update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.hashers import make_password,check_password
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q,Sum,Avg,Count,Prefetch
from django.http import HttpResponse,JsonResponse,Http404
from django.shortcuts import render,redirect,get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .models import *
from .forms import *
from .services import cart_rows,plans,checkout_plans,add_cart,merge_cart,create_order,simulate_payment,change_status,TRANSITIONS
from .security import client_ip
from .surfaces import SURFACE_CHOICES,SURFACE_SOURCES,surface_details,surface_guide
from .model_details import model_details
from .catalog_display import available_variants,prepare_cards
from .catalog_filters import active_filter_links
from .brand_explorer import brand_collections
from .home_campaigns import home_campaigns

def safe_next(request,default='home'):
    url=request.POST.get('next') or request.GET.get('next','')
    return url if url_has_allowed_host_and_scheme(url,{request.get_host()},require_https=request.is_secure()) else reverse(default)
def limited(request,action,limit=10,seconds=900):
    key=salted_hmac('throttle',client_ip(request)+'|'+action).hexdigest()
    with transaction.atomic():
        counter,_=RequestCounter.objects.get_or_create(key=key)
        counter=RequestCounter.objects.select_for_update().get(pk=counter.pk)
        if (timezone.now()-counter.started_at).total_seconds()>seconds: counter.count=0; counter.started_at=timezone.now()
        counter.count+=1; counter.save()
        return counter.count>limit
def staff_required(view):
    @wraps(view)
    @login_required
    def wrapper(request,*a,**kw):
        if not request.user.is_staff: raise Http404
        return view(request,*a,**kw)
    return wrapper
def home(request):
    products=Product.objects.filter(active=True).prefetch_related('photos')
    surfaces=[{'code':code,'label':label,'description':surface_details(code)} for code,label in SURFACE_CHOICES]
    return render(request,'shop/home.html',{'campaigns':home_campaigns(products),'products':products.filter(featured=True)[:8],'brand_groups':brand_collections(),'surface_shortcuts':surfaces})
def catalog(request):
    products=Product.objects.filter(active=True)
    query=request.GET.get('q','').strip()[:120]
    if query: products=products.filter(Q(name__icontains=query)|Q(series__icontains=query)|Q(edition__icontains=query)|Q(brand__icontains=query))
    brands=list(dict.fromkeys(code for code in request.GET.getlist('marca') if code in dict(Product.BRANDS)))
    if brands: products=products.filter(brand__in=brands)
    allowed_surfaces={code for code,_ in SURFACE_CHOICES}
    surfaces=list(dict.fromkeys(code for code in request.GET.getlist('suela') if code in allowed_surfaces))
    size=request.GET.get('talla','')
    size_number=int(size) if size in {str(n) for n in range(39,46)} else None
    if size_number is None: size=''
    for field,lookup in [('min','full_price__gte'),('max','full_price__lte')]:
        try:
            if request.GET.get(field):
                value=Decimal(request.GET[field])
                if value.is_finite() and 0<=value<=1_000_000: products=products.filter(**{lookup:value})
        except (ValueError,ArithmeticError,ValidationError): pass
    # Facet counts reflect the search, brand, price and size selections.
    facet_variants=available_variants(size_number).filter(product_id__in=products.values('pk'))
    surface_counts={row['surface']:row['total'] for row in facet_variants.values('surface').annotate(total=Count('product_id',distinct=True))}
    matching_variants=available_variants(size_number)
    if surfaces: matching_variants=matching_variants.filter(surface__in=surfaces)
    match_variants=bool(surfaces or size_number is not None)
    if match_variants:
        products=products.filter(pk__in=matching_variants.values('product_id'))
    products=products.prefetch_related('photos','surface_variants')
    if match_variants:
        products=products.prefetch_related(Prefetch('variants',queryset=matching_variants,to_attr='matching_variants'))
    order=request.GET.get('orden','relevancia')
    products=products.order_by({'precio':'full_price','precio-desc':'-full_price','nombre':'name','novedades':'-year'}.get(order,'-featured'),'name','pk')
    page=Paginator(products,12).get_page(request.GET.get('pagina'))
    prepare_cards(page.object_list,surfaces,match_variants)
    querydict=request.GET.copy(); querydict.pop('pagina',None)
    surface_options=[{'code':code,'label':label,'description':surface_details(code),'count':surface_counts.get(code,0)} for code,label in SURFACE_CHOICES]
    return render(request,'shop/catalog.html',{'page':page,'q':query,'brands':brands,'surfaces':surfaces,'size':size,'sort':order,'querystring':querydict.urlencode(),'all_brands':Product.BRANDS,'size_options':range(39,46),'surface_options':surface_options,'active_filters':active_filter_links(request.GET)})
def product(request,slug):
    p=get_object_or_404(Product.objects.prefetch_related('photos','variants','surface_variants'),slug=slug,active=True)
    surface_options=list(p.surface_variants.all())
    selected_code=request.GET.get('suela',p.surface)
    selected_surface=next((option for option in surface_options if option.code==selected_code),None)
    if selected_surface is None:
        selected_surface=next((option for option in surface_options if option.code==p.surface),None)
    if selected_surface is None and surface_options:
        selected_surface=surface_options[0]
    selected_surface_code=selected_surface.code if selected_surface else p.surface
    gallery=selected_surface.gallery if selected_surface else p.gallery
    if not gallery: gallery=p.gallery
    size_variants=p.variants.filter(surface=selected_surface_code).order_by('size')
    reviews=p.reviews.filter(approved=True).select_related('user')
    related_brand=request.GET.get('marca',p.brand)
    if related_brand not in {'todas',*(code for code,label in Product.BRANDS)}:
        related_brand=p.brand
    related=Product.objects.filter(active=True).exclude(pk=p.pk).prefetch_related('photos').order_by('-featured','name')
    if related_brand!='todas':
        related=related.filter(brand=related_brand)
    return render(request,'shop/product.html',{'product':p,'hero_cutout':p.slug=='adidas-nemeziz-17-1-dust-storm' and selected_surface_code==p.surface and (settings.BASE_DIR/'static/store/hero-nemeziz.png').exists(),'gallery':gallery,'surface_options':surface_options,'selected_surface':selected_surface,'selected_surface_code':selected_surface_code,'surface_details':surface_details(selected_surface_code),'surface_guide':surface_guide(selected_surface_code),'surface_sources':SURFACE_SOURCES,'model_details':model_details(p.slug),'size_variants':size_variants,'plans':plans(p.full_price),'reviews':reviews,'rating':reviews.aggregate(v=Avg('rating'))['v'],'related':related,'related_brand':related_brand,'related_brands':[('todas','Todas'),*Product.BRANDS],'review_form':ReviewForm()})
@require_POST
def cart_add(request):
    try:
        v=get_object_or_404(Variant.objects.select_related('product'),pk=request.POST.get('variant'))
        add_cart(request,v,int(request.POST.get('quantity',1)))
        messages.success(request,'Producto anadido al carrito.')
    except (ValidationError,ValueError,TypeError) as e: messages.error(request,str(e.messages[0] if isinstance(e,ValidationError) else 'Selecciona una talla valida.'))
    return redirect('checkout' if request.POST.get('intent')=='buy' else 'cart')
def cart(request):
    rows=cart_rows(request); total=sum((r['total'] for r in rows),Decimal(0))
    return render(request,'shop/cart.html',{'rows':rows,'total':total,'plans':checkout_plans(rows)})
@require_POST
def cart_update(request):
    try: add_cart(request,get_object_or_404(Variant.objects.select_related('product'),pk=request.POST.get('variant')),int(request.POST.get('quantity',0)),replace=True)
    except (ValueError,TypeError,ValidationError) as e: messages.error(request,e.messages[0] if isinstance(e,ValidationError) else 'Cantidad no valida.')
    return redirect('cart')
@login_required
@require_POST
def favorite(request,pk):
    p=get_object_or_404(Product,pk=pk,active=True)
    obj,created=Favorite.objects.get_or_create(user=request.user,product=p)
    if not created: obj.delete()
    return redirect(safe_next(request,'favorites'))
@login_required
def favorites(request):
    return render(request,'shop/favorites.html',{'products':Product.objects.filter(favorite__user=request.user,active=True).prefetch_related('photos')})
def register(request):
    if request.user.is_authenticated: return redirect('account')
    form=RegisterForm(request.POST or None)
    if request.method=='POST':
        if limited(request,'register',5,3600): return render(request,'shop/locked.html',status=429)
        if form.is_valid():
            u=form.save(commit=False); code=secrets.token_urlsafe(24); u.recovery_hash=make_password(code); u.save()
            login(request,u,backend='django.contrib.auth.backends.ModelBackend'); merge_cart(request)
            request.session['new_recovery_code']=code
            messages.success(request,'Tu cuenta ya esta lista. Guarda tu codigo de recuperacion en un lugar privado.')
            return redirect('account')
    return render(request,'shop/auth.html',{'form':form,'mode':'register'})
def sign_in(request):
    if request.user.is_authenticated: return redirect('account')
    form=LoginForm(request,data=request.POST or None)
    if request.method=='POST' and form.is_valid():
        login(request,form.get_user()); merge_cart(request)
        return redirect(safe_next(request,'account'))
    return render(request,'shop/auth.html',{'form':form,'mode':'login'})
@require_POST
def sign_out(request): logout(request); return redirect('home')
def recover(request):
    form=RecoverForm(request.POST or None)
    if request.method=='POST':
        if limited(request,'recover',5,900): return render(request,'shop/locked.html',status=429)
        if form.is_valid():
            u=User.objects.filter(email__iexact=form.cleaned_data['email'],is_active=True,is_staff=False).first()
            if u and check_password(form.cleaned_data['code'],u.recovery_hash):
                u.set_password(form.cleaned_data['password1']); u.recovery_hash=''; u.save()
                messages.success(request,'Contrasena actualizada. Inicia sesion y genera otro codigo en tu perfil.')
                return redirect('login')
            form.add_error(None,'El correo o el codigo de recuperacion no son validos.')
    return render(request,'shop/auth.html',{'form':form,'mode':'recover'})
@login_required
def account(request):
    form=PasswordChangeForm(request.user,request.POST or None)
    if request.method=='POST' and form.is_valid():
        u=form.save(); update_session_auth_hash(request,u); messages.success(request,'Contrasena actualizada.'); return redirect('account')
    code=request.session.pop('new_recovery_code',None)
    return render(request,'shop/account.html',{'form':form,'recovery_code':code,'addresses':Address.objects.filter(user=request.user),'orders':request.user.orders.all()[:4]})
@login_required
@require_POST
def recovery_code(request):
    if not request.user.check_password(request.POST.get('password','')): messages.error(request,'Confirma tu contrasena para generar el codigo.'); return redirect('account')
    code=secrets.token_urlsafe(24); request.user.recovery_hash=make_password(code); request.user.save(update_fields=['recovery_hash'])
    request.session['new_recovery_code']=code; return redirect('account')
@login_required
def address(request,pk=None):
    obj=get_object_or_404(Address,pk=pk,user=request.user) if pk else None
    form=AddressForm(request.POST or None,instance=obj)
    if request.method=='POST' and form.is_valid():
        a=form.save(commit=False); a.user=request.user; a.save(); messages.success(request,'Direccion guardada.'); return redirect('account')
    return render(request,'shop/form.html',{'form':form,'title':'Tu direccion','subtitle':'Se utilizara unicamente en los pedidos simulados.'})
@login_required
@require_POST
def delete_address(request,pk): get_object_or_404(Address,pk=pk,user=request.user).delete(); return redirect('account')
@login_required
def checkout(request):
    if request.method=='POST' and limited(request,'checkout',30,3600): return render(request,'shop/locked.html',status=429)
    rows=cart_rows(request)
    if not rows and request.method!='POST': return redirect('cart')
    nonce=request.session.setdefault('checkout_nonce',str(uuid.uuid4()))
    a=Address.objects.filter(user=request.user).last()
    initial={f:getattr(a,f) for f in ['recipient','phone','department','city','district','street','reference']} if a else {'recipient':request.user.get_full_name()}
    initial['nonce']=nonce
    form=CheckoutForm(request.POST or None,initial=initial)
    if request.method=='POST' and form.is_valid():
        data=form.cleaned_data
        existing=Order.objects.filter(nonce=data['nonce'],user=request.user).first()
        if existing: return redirect('order',pk=existing.pk)
        if str(data['nonce'])!=nonce: form.add_error(None,'El formulario caduco. Actualiza la pagina.')
        else:
            try:
                payload={f:data[f] for f in ['recipient','phone','department','city','district','street','reference']}
                o=create_order(request,data['plan'],payload,data['nonce'])
                request.session.pop('checkout_nonce',None); return redirect('order',pk=o.pk)
            except ValidationError as e: form.add_error(None,e.messages[0])
    total=sum((r['total'] for r in rows),Decimal(0))
    return render(request,'shop/checkout.html',{'form':form,'rows':rows,'total':total,'plans':checkout_plans(rows)})
@login_required
def orders(request): return render(request,'shop/orders.html',{'orders':request.user.orders.all()})
@login_required
def order(request,pk):
    o=get_object_or_404(Order.objects.prefetch_related('items__variant__product__photos','items__variant__product__surface_variants','payments','events','incidents'),pk=pk,user=request.user)
    nonce=str(uuid.uuid4()); request.session.setdefault('payment_nonces',{})[str(o.pk)]=nonce; request.session.modified=True
    return render(request,'shop/order.html',{'order':o,'payment_nonce':nonce,'incident_form':IncidentForm()})
@login_required
@require_POST
def pay(request,pk):
    o=get_object_or_404(Order,pk=pk,user=request.user)
    try:
        nonce=uuid.UUID(request.POST.get('nonce',''))
        prior=Payment.objects.filter(nonce=nonce,order=o).exists()
        if not prior and request.session.get('payment_nonces',{}).get(str(pk))!=str(nonce): raise ValidationError('El formulario de pago caduco.')
        o,p=simulate_payment(o.pk,request.user,nonce,request.POST.get('method'),request.POST.get('outcome'),request.POST.get('balance')=='1')
        messages.success(request,'Pago simulado aprobado. No hubo ningun cobro real.') if p.status=='approved' else messages.error(request,'Pago simulado rechazado. Puedes volver a intentarlo.')
    except (ValueError,ValidationError) as e: messages.error(request,e.messages[0] if isinstance(e,ValidationError) else 'Operacion no valida.')
    return redirect('order',pk=pk)
@login_required
@require_POST
def cancel(request,pk):
    get_object_or_404(Order,pk=pk,user=request.user)
    try: change_status(pk,request.user,'cancelled','Cancelacion solicitada por el cliente.'); messages.success(request,'Pedido cancelado.')
    except ValidationError as e: messages.error(request,e.messages[0])
    return redirect('order',pk=pk)
@login_required
@require_POST
def incident(request,pk):
    o=get_object_or_404(Order,pk=pk,user=request.user); form=IncidentForm(request.POST)
    if form.is_valid():
        i=form.save(commit=False); i.order=o; i.save(); messages.success(request,'Tu incidencia fue registrada.')
    else: messages.error(request,'Revisa el asunto y el mensaje de tu incidencia.')
    return redirect('order',pk=pk)
@login_required
@require_POST
def review(request,pk):
    p=get_object_or_404(Product,pk=pk,active=True); form=ReviewForm(request.POST)
    if not OrderItem.objects.filter(order__user=request.user,order__status='delivered',variant__product=p).exists(): messages.error(request,'Puedes opinar despues de recibir un pedido de este producto.')
    elif form.is_valid():
        Review.objects.update_or_create(user=request.user,product=p,defaults=form.cleaned_data); messages.success(request,'Tu opinion quedo registrada.')
    return redirect('product',slug=p.slug)
def contact(request):
    form=ContactForm(request.POST or None)
    if request.method=='POST':
        if limited(request,'contact',5,3600): return render(request,'shop/locked.html',status=429)
        if form.is_valid(): form.save(); messages.success(request,'Mensaje recibido. Puedes seguir su gestion con el administrador de la demostracion.'); return redirect('contact')
    return render(request,'shop/contact.html',{'form':form})
def policy(request,kind):
    if kind not in ('privacidad','terminos','envios','cambios'): raise Http404
    return render(request,'shop/policy.html',{'kind':kind})
@login_required
def export_account(request):
    data={'email':request.user.email,'nombre':request.user.get_full_name(),'direcciones':list(Address.objects.filter(user=request.user).values('recipient','phone','department','city','district','street','reference')),'pedidos':[{'numero':o.number,'estado':o.status,'total':str(o.total),'pagado':str(o.paid),'simulado':True} for o in request.user.orders.all()]}
    response=JsonResponse(data,json_dumps_params={'ensure_ascii':False,'indent':2}); response['Content-Disposition']='attachment; filename="mis-datos-zws.json"'; return response
@login_required
@require_POST
def delete_account(request):
    if request.user.is_staff or not request.user.check_password(request.POST.get('password','')): messages.error(request,'No se pudo eliminar la cuenta. Confirma la contrasena.'); return redirect('account')
    if request.user.orders.filter(status__in=['purchased','shipped','incident']).exists():
        messages.error(request,'Primero solicita el cierre de tus pedidos e incidencias pendientes.'); return redirect('account')
    with transaction.atomic():
        for o in request.user.orders.exclude(status__in=['cancelled','delivered','purchased','shipped','incident']): change_status(o.pk,request.user,'cancelled')
        u=request.user; logout(request); u.delete()
    messages.success(request,'Tu cuenta y sus datos de demostracion fueron eliminados.'); return redirect('home')
@login_required
def staff_otp(request):
    if not request.user.is_staff: raise Http404
    secret=request.user.otp_secret or request.session.setdefault('staff_setup_secret',pyotp.random_base32())
    setup=not bool(request.user.otp_secret)
    error=''
    if request.method=='POST':
        if limited(request,'otp',10,900): return render(request,'shop/locked.html',status=429)
        code=request.POST.get('code','').strip(); now=int(time.time()//30)
        matched=next((n for n in (now-1,now,now+1) if pyotp.TOTP(secret).at(n*30)==code),None)
        with transaction.atomic():
            u=User.objects.select_for_update().get(pk=request.user.pk)
            if matched is not None and matched>u.otp_last_counter:
                u.otp_secret=secret; u.otp_last_counter=matched; u.save(update_fields=['otp_secret','otp_last_counter'])
                request.session['staff_otp_user']=str(u.pk); request.session.pop('staff_setup_secret',None)
                return redirect('dashboard')
        error='Codigo no valido o ya utilizado. Espera el siguiente codigo.'
    qr=''
    if setup:
        uri=pyotp.TOTP(secret).provisioning_uri(request.user.email,issuer_name='Zapatillas Willyam Store')
        qr='data:image/svg+xml;base64,'+base64.b64encode(qrcode.make(uri,image_factory=qrcode.image.svg.SvgPathImage).to_string()).decode()
    return render(request,'shop/otp.html',{'setup':setup,'secret':secret if setup else '', 'qr':qr,'error':error})
@staff_required
def dashboard(request):
    active=Order.objects.exclude(status__in=['payment','cancelled'])
    metrics=active.aggregate(sales=Sum('total'),paid=Sum('paid'),supplier=Sum('supplier_cost_paid'),capital=Sum('capital_committed'),cost=Sum('cost'),acquisition=Sum('acquisition_cost'),shipping=Sum('shipping'))
    metrics={k:v or Decimal(0) for k,v in metrics.items()}; metrics['balance']=metrics['sales']-metrics['paid']; metrics['margin']=metrics['sales']-metrics['cost']-metrics['shipping']; metrics['gross']=metrics['sales']-metrics['acquisition']-metrics['shipping']
    return render(request,'shop/dashboard.html',{'metrics':metrics,'orders':Order.objects.select_related('user')[:30],'incidents':Incident.objects.filter(resolved=False).select_related('order'),'pending_products':Product.objects.filter(needs_review=True),'messages_count':ContactMessage.objects.filter(answered=False).count()})
@staff_required
def staff_order(request,pk):
    o=get_object_or_404(Order,pk=pk)
    form=StaffOrderForm(request.POST or None,initial={'status':o.status,'supplier_reference':o.supplier_reference,'supplier_cost_paid':o.supplier_cost_paid,'carrier':o.carrier,'tracking_code':o.tracking_code,'tracking_url':o.tracking_url})
    if request.method=='POST' and form.is_valid():
        d=form.cleaned_data
        try:
            with transaction.atomic():
                StoreConfig.objects.select_for_update().get(pk=StoreConfig.current().pk)
                locked=Order.objects.select_for_update().get(pk=o.pk)
                if d['status']=='verified' and not d['verified_supplier']: raise ValidationError('Confirma la verificacion del proveedor.')
                locked.supplier_reference=d['supplier_reference']; locked.supplier_cost_paid=d['supplier_cost_paid'] or 0
                if locked.supplier_cost_paid>locked.cost: raise ValidationError('El costo supera el presupuesto del pedido. Registra una incidencia antes de continuar.')
                locked.save(update_fields=['supplier_reference','supplier_cost_paid'])
                if d['status']!=locked.status: change_status(o.pk,request.user,d['status'],d['message'],d)
                else:
                    locked.carrier=d['carrier']; locked.tracking_code=d['tracking_code']; locked.tracking_url=d['tracking_url']; locked.save()
            messages.success(request,'Pedido actualizado.'); return redirect('staff_order',pk=o.pk)
        except ValidationError as e: form.add_error(None,e.messages[0])
    return render(request,'shop/staff_order.html',{'order':o,'form':form})
@staff_required
def export_orders(request):
    out=io.StringIO(); writer=csv.writer(out); writer.writerow(['Pedido','Cliente','Estado','TotalPEN','PagadoPEN','SaldoPEN','Simulado'])
    def safe(value):
        s=str(value); return "'"+s if s.startswith(('=','+','-','@','\t','\r')) else s
    for o in Order.objects.select_related('user'): writer.writerow([o.number,safe(o.user.email),o.get_status_display(),str(o.total),str(o.paid),str(o.balance),'SI'])
    response=HttpResponse('\ufeff'+out.getvalue(),content_type='text/csv; charset=utf-8'); response['Content-Disposition']='attachment; filename="pedidos-simulados.csv"'; return response
def health(request): return JsonResponse({'service':'willyam-store','status':'ok','payments':'simulated'})
@staff_required
def import_catalog(request):
    error=''
    if request.method=='POST':
        f=request.FILES.get('file')
        try:
            if not f or f.size>1024*1024: raise ValidationError('Selecciona un CSV de hasta1MB.')
            data=list(csv.DictReader(io.StringIO(f.read().decode('utf-8-sig'))))
            required={'slug','brand','name','full_price','cost_price','source_url'}
            if not data or len(data)>30 or not required.issubset(data[0]): raise ValidationError('Revisa las columnas del archivo y el limite de30filas.')
            supplier,_=Supplier.objects.get_or_create(name='Carga asistida pendiente',defaults={'notes':'Referencia manual. Sin conexion automatica a inventario externo.'})
            with transaction.atomic():
                for row in data:
                    if Product.objects.filter(slug=row['slug']).exists(): raise ValidationError('Ya existe el slug '+row['slug'])
                    p=Product(slug=row['slug'],brand=row['brand'].lower(),name=row['name'],full_price=Decimal(row['full_price']),cost_price=Decimal(row['cost_price']),source_url=row['source_url'],description=row.get('description','Ficha pendiente de verificacion.'),supplier=supplier,active=False,needs_review=True)
                    p.full_clean(); p.save()
            messages.success(request,f'{len(data)}referencias importadas como borrador. Revisa fotos, variantes y precios antes de publicarlas.'); return redirect('dashboard')
        except (ValidationError,ValueError,ArithmeticError,UnicodeError) as e:
            error=e.messages[0] if isinstance(e,ValidationError) else 'El archivo tiene datos o importes no validos.'
    return render(request,'shop/import.html',{'error':error})
