from django.urls import path
from . import views as v
from .brand_explorer import brands
urlpatterns=[path('',v.home,name='home'),path('productos/',v.catalog,name='catalog'),path('productos/<slug:slug>/',v.product,name='product'),
path('marcas/',brands,name='brands'),
path('carrito/',v.cart,name='cart'),path('carrito/agregar/',v.cart_add,name='cart_add'),path('carrito/actualizar/',v.cart_update,name='cart_update'),
path('favoritos/',v.favorites,name='favorites'),path('favoritos/<int:pk>/',v.favorite,name='favorite'),
path('cuenta/',v.account,name='account'),path('cuenta/crear/',v.register,name='register'),path('cuenta/ingresar/',v.sign_in,name='login'),path('cuenta/salir/',v.sign_out,name='logout'),path('cuenta/recuperar/',v.recover,name='recover'),path('cuenta/codigo/',v.recovery_code,name='recovery_code'),path('cuenta/exportar/',v.export_account,name='export_account'),path('cuenta/eliminar/',v.delete_account,name='delete_account'),
path('cuenta/direcciones/nueva/',v.address,name='address_new'),path('cuenta/direcciones/<int:pk>/',v.address,name='address_edit'),path('cuenta/direcciones/<int:pk>/eliminar/',v.delete_address,name='address_delete'),path('cuenta/verificacion/',v.staff_otp,name='staff_otp'),
path('checkout/',v.checkout,name='checkout'),path('pedidos/',v.orders,name='orders'),path('pedidos/<uuid:pk>/',v.order,name='order'),path('pedidos/<uuid:pk>/pagar/',v.pay,name='pay'),path('pedidos/<uuid:pk>/cancelar/',v.cancel,name='cancel'),path('pedidos/<uuid:pk>/incidencia/',v.incident,name='incident'),path('productos/<int:pk>/opinar/',v.review,name='review'),
path('contacto/',v.contact,name='contact'),path('informacion/<slug:kind>/',v.policy,name='policy'),path('gestion/',v.dashboard,name='dashboard'),path('gestion/pedidos/<uuid:pk>/',v.staff_order,name='staff_order'),path('gestion/exportar/',v.export_orders,name='export_orders'),path('gestion/importar/',v.import_catalog,name='import_catalog'),path('salud/',v.health,name='health')]
