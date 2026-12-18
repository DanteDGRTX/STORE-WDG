from decimal import Decimal
from uuid import UUID
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from .models import StoreConfig,Product,Variant,CartItem,Order,OrderItem,Payment,OrderEvent,money

def plans(base,config=None):
    config=config or StoreConfig.current()
    out=[]
    for code,label,percent,markup in [('flexible','Pago flexible',20,config.flexible_markup),('preferred','Pago preferente',50,config.preferred_markup),('full','Pago completo',100,Decimal(0))]:
        markup=Decimal(markup)
        price=money(base*(1+markup/100)+config.shipping_cost)
        advance=money(price*Decimal(percent)/100)
        out.append({'code':code,'label':label,'percent':percent,'total':price,'advance':advance,'balance':money(price-advance),'markup':markup})
    return out
def checkout_plans(rows,config=None):
    config=config or StoreConfig.current()
    quotes=plans(sum((r['total'] for r in rows),Decimal(0)),config)
    for q in quotes:
        q['total']=money(sum((money(r['product'].full_price*(1+q['markup']/100))*r['quantity'] for r in rows),Decimal(0))+config.shipping_cost)
        q['advance']=money(q['total']*q['percent']/100)
        q['balance']=money(q['total']-q['advance'])
    return quotes

def cart_rows(request):
    rows=[]
    if request.user.is_authenticated:
        items=[(x.variant,x.quantity) for x in CartItem.objects.filter(user=request.user).select_related('variant__product').prefetch_related('variant__product__photos','variant__product__surface_variants')]
    else:
        raw=request.session.get('cart',{})
        variants=Variant.objects.filter(pk__in=[int(k) for k in raw if str(k).isdigit()]).select_related('product').prefetch_related('product__photos','product__surface_variants')
        items=[(v,int(raw.get(str(v.pk),0))) for v in variants]
    for variant,quantity in items:
        if quantity>0: rows.append({'variant':variant,'product':variant.product,'quantity':quantity,'total':money(variant.product.full_price*quantity)})
    return rows

def add_cart(request,variant,quantity,replace=False):
    if quantity and (not variant.available or not variant.product.active or variant.product.needs_review): raise ValidationError('Esta variante requiere verificacion antes de comprar.')
    if not 0<=quantity<=10: raise ValidationError('La cantidad debe estar entre1y10.')
    if request.user.is_authenticated:
        with transaction.atomic():
            item,_=CartItem.objects.select_for_update().get_or_create(user=request.user,variant=variant)
            old=item.quantity if not _ else 0
            final=quantity if replace else old+quantity
            if final>10 or final>variant.quantity: raise ValidationError('La cantidad supera la disponibilidad de demostracion.')
            if final==0: item.delete()
            else: item.quantity=final; item.save()
    else:
        raw=request.session.get('cart',{}).copy()
        final=quantity if replace else int(raw.get(str(variant.pk),0))+quantity
        if final>10 or final>variant.quantity: raise ValidationError('La cantidad supera la disponibilidad de demostracion.')
        if final==0: raw.pop(str(variant.pk),None)
        else: raw[str(variant.pk)]=final
        request.session['cart']=raw

def merge_cart(request):
    raw=request.session.pop('cart',{})
    for key,qty in raw.items():
        try: add_cart(request,Variant.objects.select_related('product').get(pk=int(key)),int(qty))
        except (Variant.DoesNotExist,ValueError,ValidationError): continue

@transaction.atomic
def create_order(request,plan,address,nonce):
    nonce=UUID(str(nonce))
    existing=Order.objects.filter(nonce=nonce,user=request.user).first()
    if existing: return existing
    cfg=StoreConfig.objects.select_for_update().get(pk=StoreConfig.current().pk)
    if not cfg.accepting_orders: raise ValidationError('La tienda no esta recibiendo pedidos en este momento.')
    rows=cart_rows(request)
    if not rows: raise ValidationError('Tu carrito esta vacio.')
    total_full=sum((r['total'] for r in rows),Decimal(0))
    quote=next((p for p in checkout_plans(rows,cfg) if p['code']==plan),None)
    if quote is None: raise ValidationError('Modalidad no valida.')
    cost=Decimal(0); acquisition=Decimal(0)
    for row in rows:
        v=Variant.objects.select_for_update().select_related('product__supplier').get(pk=row['variant'].pk)
        if not v.available or not v.product.active or not v.product.supplier.active or v.product.needs_review or v.quantity<row['quantity']:
            raise ValidationError('La disponibilidad cambio. Revisa tu carrito antes de continuar.')
        cost+=v.product.landed_cost*row['quantity']; acquisition+=v.product.cost_price*row['quantity']
    order=Order.objects.create(user=request.user,nonce=nonce,plan=plan,subtotal=quote['total']-cfg.shipping_cost,shipping=cfg.shipping_cost,total=quote['total'],advance=quote['advance'],cost=money(cost),acquisition_cost=money(acquisition),address=address)
    markup={'flexible':cfg.flexible_markup,'preferred':cfg.preferred_markup,'full':Decimal(0)}[plan]
    for row in rows:
        v=row['variant']; price=money(v.product.full_price*(1+markup/100))
        OrderItem.objects.create(order=order,variant=v,name=v.product.name,size=v.size,color=v.color,quantity=row['quantity'],unit_price=price,total=money(price*row['quantity']))
    OrderEvent.objects.create(order=order,status='payment',message='Pedido registrado. Esperando el pago simulado.',actor=request.user)
    CartItem.objects.filter(user=request.user).delete()
    return order

@transaction.atomic
def simulate_payment(order_id,user,nonce,method,outcome,balance=False):
    cfg=StoreConfig.objects.select_for_update().get(pk=StoreConfig.current().pk)
    order=Order.objects.select_for_update().get(pk=order_id,user=user)
    nonce=UUID(str(nonce))
    old=Payment.objects.filter(nonce=nonce).first()
    if old:
        if old.order_id!=order.pk: raise ValidationError('Operacion no valida.')
        return order,old
    if order.status in ('cancelled','delivered'): raise ValidationError('Este pedido ya esta cerrado.')
    if method not in dict(Payment._meta.get_field('method').choices) or outcome not in ('approved','declined'): raise ValidationError('Seleccion de pago no valida.')
    amount=order.balance if balance else min(order.advance,order.balance)
    if amount<=0 or (not balance and order.paid>=order.advance): raise ValidationError('Ese pago ya fue registrado.')
    if outcome=='approved' and not order.stock_reserved:
        if not cfg.accepting_orders: raise ValidationError('Los pedidos estan temporalmente pausados.')
        open_orders=Order.objects.exclude(status__in=['payment','cancelled','delivered'])
        today=timezone.localdate()
        accepted_today=Order.objects.filter(accepted_at__date=today).count()
        if accepted_today>=cfg.daily_order_limit: raise ValidationError('Se alcanzo el limite diario del piloto. Intentalo otro dia.')
        if open_orders.count()>=cfg.open_order_limit: raise ValidationError('La capacidad de pedidos esta completa.')
        committed=open_orders.aggregate(v=Sum('capital_committed'))['v'] or 0
        needed=max(Decimal(0),order.cost-amount)
        if committed+needed>cfg.capital_limit: raise ValidationError('El limite de capital disponible no permite aceptar este pedido con esa modalidad.')
        items=list(order.items.select_related('variant__product').order_by('variant_id'))
        fresh_cost=sum((i.variant.product.landed_cost*i.quantity for i in items),Decimal(0))
        if fresh_cost>order.cost: raise ValidationError('El costo del proveedor cambio. El pedido requiere revision; no se registro el pago.')
        for item in items:
            v=Variant.objects.select_for_update().select_related('product').get(pk=item.variant_id)
            if not v.available or v.quantity<item.quantity or v.product.needs_review or not v.product.active: raise ValidationError('Una variante necesita nueva verificacion. No se registro el pago.')
            v.quantity-=item.quantity; v.save(update_fields=['quantity'])
        order.stock_reserved=True
    payment=Payment.objects.create(order=order,nonce=nonce,amount=amount,status=outcome,method=method,simulated=True)
    if outcome=='approved':
        order.paid=money(order.paid+amount)
        order.capital_committed=max(Decimal(0),order.cost-order.paid)
        if order.status=='payment': order.status='review'; order.accepted_at=timezone.now()
        order.save()
        OrderEvent.objects.create(order=order,status=order.status,message='Pago simulado aprobado. No se realizo ningun cobro real.',actor=user)
    return order,payment

TRANSITIONS={'payment':{'cancelled'},'review':{'verified','incident','cancelled'},'verified':{'purchased','incident','cancelled'},'purchased':{'shipped','incident'},'shipped':{'delivered','incident'},'incident':{'review','verified','purchased','shipped','cancelled'},'delivered':set(),'cancelled':set()}
@transaction.atomic
def change_status(order_id,user,target,message='',tracking=None):
    StoreConfig.objects.select_for_update().get(pk=StoreConfig.current().pk)
    order=Order.objects.select_for_update().get(pk=order_id)
    if not user.is_staff and (order.user_id!=user.pk or target!='cancelled' or order.status not in ('payment','review','verified')): raise ValidationError('No puedes realizar esta accion.')
    if target not in TRANSITIONS.get(order.status,set()): raise ValidationError('El cambio de estado no esta permitido.')
    if target=='delivered' and order.balance>0: raise ValidationError('Primero registra el saldo simulado pendiente.')
    if target=='purchased' and not order.supplier_reference: raise ValidationError('Registra antes la referencia de compra al proveedor.')
    if target=='shipped' and not (tracking and tracking.get('tracking_code') and tracking.get('carrier')): raise ValidationError('Indica transportista y codigo de seguimiento.')
    if target=='cancelled':
        if order.stock_reserved:
            for item in order.items.order_by('variant_id'):
                v=Variant.objects.select_for_update().get(pk=item.variant_id); v.quantity+=item.quantity; v.save(update_fields=['quantity'])
        Payment.objects.filter(order=order,status='approved').update(status='refunded')
        order.paid=0; order.capital_committed=0; order.stock_reserved=False
        message=(message+' Devolucion simulada registrada, sin movimiento de dinero.').strip()
    if target=='delivered': order.capital_committed=0
    if tracking:
        for key in ('carrier','tracking_code','tracking_url'): setattr(order,key,tracking.get(key,''))
    order.status=target; order.save()
    OrderEvent.objects.create(order=order,status=target,message=message or dict(Order.STATUS)[target],actor=user)
    return order
