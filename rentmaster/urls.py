# urls.py
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from .views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', custom_logout, name='logout'),
    path('user_pisos/', user_pisos, name='user_pisos'),
    path('piso/<int:piso_id>/', piso_detail, name='piso_detail'),
    path('solicitar_alquiler_piso/<int:piso_id>/', solicitar_alquiler_piso, name='solicitar_alquiler_piso'),
    path('solicitar_alquiler_habitaciones/<int:piso_id>/', solicitar_alquiler_habitaciones, name='solicitar_alquiler_habitaciones'),
    path('confirmar_pago/<int:ingreso_id>/', confirmar_pago, name='confirmar_pago'),
    path('gasto/add/<int:piso_id>/', gasto_add, name='gasto_add'),
    path('inquilino/<int:inquilino_id>/', inquilino_detail, name='inquilino_detail'),
    path('inquilino/<int:inquilino_id>/delete/', inquilino_delete, name='inquilino_delete'),
    path('habitacion/<int:piso_id>/<str:letra>/edit/', habitacion_edit, name='habitacion_edit'),
    path('ingreso/<int:ingreso_id>/delete/', ingreso_delete, name='ingreso_delete'),
    path('piso/<int:piso_id>/seleccion_mes_consumos/', seleccion_mes_consumos, name='seleccion_mes_consumos'),
    path('piso/<int:piso_id>/solicitar_consumos/<int:mes>/<int:anio>/', solicitar_consumos, name='solicitar_consumos'),
    path('gasto/<int:id>/delete/', gasto_delete, name='gasto_delete'),
    path('ingreso/<int:ingreso_id>/confirmar_pago/', confirmar_pago, name='confirmar_pago'),
    path('piso/<int:piso_id>/editar/', editar_piso, name='editar_piso'),
    path('piso/<int:piso_id>/amortizacion/', piso_amortizacion, name='piso_amortizacion'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)