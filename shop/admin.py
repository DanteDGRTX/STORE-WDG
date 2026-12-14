from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *
admin.site.site_header='Willyam Store · Administracion'
admin.site.site_title='Willyam Store'
admin.site.index_title='Catalogo, operacion y configuracion'
@admin.register(User)
class StoreUserAdmin(UserAdmin):
    ordering=['email']; list_display=['email','first_name','is_active','is_staff']
    search_fields=['email','first_name','last_name']
    fieldsets=[(None,{'fields':['email','password']}),('Perfil',{'fields':['first_name','last_name']}),('Permisos',{'fields':['is_active','is_staff','is_superuser','groups','user_permissions']}),('Fechas',{'fields':['last_login','date_joined']})]
    add_fieldsets=[(None,{'classes':['wide'],'fields':['email','first_name','password1','password2']})]
class VariantInline(admin.TabularInline): model=Variant; extra=1
class PhotoInline(admin.TabularInline): model=ProductPhoto; extra=1
class ProductSurfaceInline(admin.TabularInline): model=ProductSurface; extra=0
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display=['name','brand','full_price','cost_price','active','needs_review','last_checked']
    list_filter=['brand','active','needs_review','surface']; search_fields=['name','edition','slug']
    prepopulated_fields={'slug':['name']}; inlines=[ProductSurfaceInline,VariantInline,PhotoInline]
    readonly_fields=['updated_at','landed_cost','estimated_net_margin']; actions=['mark_verified','pause_products']
    def save_model(self,request,obj,form,change):
        if change and any(x in form.changed_data for x in ('cost_price','full_price','logistics_cost','tax_reserve','payment_fee','operating_cost','source_url')):
            obj.needs_review=True; obj.last_checked=None
            self.message_user(request,'Los cambios de costo o referencia requieren nueva verificacion antes de aceptar pedidos.')
        super().save_model(request,obj,form,change)
    @admin.action(description='Marcar disponibilidad verificada (demostracion)')
    def mark_verified(self,request,queryset): queryset.update(needs_review=False,last_checked=timezone.now())
    @admin.action(description='Pausar productos seleccionados')
    def pause_products(self,request,queryset): queryset.update(active=False)
@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin): list_display=['name','website','active']; search_fields=['name']
@admin.register(StoreConfig)
class StoreConfigAdmin(admin.ModelAdmin):
    def has_add_permission(self,request): return not StoreConfig.objects.exists()
    def has_delete_permission(self,request,obj=None): return False
class ItemInline(admin.TabularInline):
    model=OrderItem; extra=0; can_delete=False
    readonly_fields=['variant','name','size','color','quantity','unit_price','total']
    def has_add_permission(self,request,obj=None): return False
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display=['number','user','status','total','paid','capital_committed','created_at']
    list_filter=['status','plan']; search_fields=['user__email','supplier_reference','tracking_code']
    readonly_fields=[f.name for f in Order._meta.fields]; inlines=[ItemInline]
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display=['order','amount','status','method','simulated','created_at']
    readonly_fields=[f.name for f in Payment._meta.fields]
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display=['order','subject','resolved','created_at']; list_filter=['resolved']; readonly_fields=['order','subject','message','created_at']
@admin.register(ContactMessage)
class ContactAdmin(admin.ModelAdmin): list_display=['name','email','answered','created_at']; list_filter=['answered']; readonly_fields=['name','email','message','created_at']
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin): list_display=['product','user','rating','approved']; list_filter=['approved']; readonly_fields=['user','product','rating','comment','created_at']
