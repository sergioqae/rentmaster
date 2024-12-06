from django.contrib import admin
from .models import *

class PisoAdmin(admin.ModelAdmin):
    list_filter = ('propietario',)

class HabitacionAdmin(admin.ModelAdmin):
    list_display = ('piso', 'letra', 'metros', 'precio_alquiler')
    list_filter = ('piso',)
    ordering = ['piso', 'letra']

class PisoFilter(admin.SimpleListFilter):
    title = 'Piso'
    parameter_name = 'piso'

    def lookups(self, request, model_admin):
        pisos = Piso.objects.all()
        return [(piso.id, piso.nombre) for piso in pisos]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(inquilino__habitacion__piso_id=self.value()) or queryset.filter(inquilino__piso_id=self.value())
        return queryset

class HabitacionFilter(admin.SimpleListFilter):
    title = 'Habitación'
    parameter_name = 'habitacion'

    def lookups(self, request, model_admin):
        habitaciones = Habitacion.objects.all()
        return [(habitacion.letra, habitacion.letra) for habitacion in habitaciones]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(inquilino__habitacion_id=self.value())
        return queryset

class IngresoAdmin(admin.ModelAdmin):
    list_display = ('formatted_fecha_solicitud', 'inquilino', 'tipo', 'importe', 'pagado', 'formatted_fecha_pagado')
    list_filter = ('inquilino', 'tipo', 'pagado')
    list_filter = (PisoFilter, HabitacionFilter, 'tipo', 'pagado')

    ordering = ['fecha_solicitud', 'inquilino']

    def formatted_fecha_solicitud(self, obj):
        return obj.fecha_solicitud.strftime('%d/%m/%Y')
    formatted_fecha_solicitud.short_description = 'Fecha Solicitud'

    def formatted_fecha_pagado(self, obj):
        return obj.fecha_pagado.strftime('%d/%m/%Y') if obj.fecha_pagado else ''
    formatted_fecha_pagado.short_description = 'Fecha Pagado'

class GastoAdmin(admin.ModelAdmin):
    list_display = ('piso', 'tipo', 'descripcion', 'importe', 'formatted_fecha_gasto')
    list_filter = ('piso', 'tipo')
    ordering = ['piso', 'tipo']

    def formatted_fecha_gasto(self, obj):
        return obj.fecha.strftime('%d/%m/%Y')
    formatted_fecha_gasto.short_description = 'Fecha Gasto'

class InquilinoAdmin(admin.ModelAdmin):
    list_display = ('piso', 'habitacion', 'nombre', 'dni', 'formatted_inicio_contrato', 'formatted_fin_contrato', 'telefono', 'mail')
    list_filter = ('piso', 'habitacion',)
    ordering = ['piso', 'habitacion', 'nombre']

    def formatted_inicio_contrato(self, obj):
        return obj.inicio_contrato.strftime('%d/%m/%Y')
    formatted_inicio_contrato.short_description = 'Inicio contrato'
    
    def formatted_fin_contrato(self, obj):
        return obj.fin_contrato.strftime('%d/%m/%Y') if obj.fin_contrato else ''
    formatted_fin_contrato.short_description = 'Fin contrato'


class TipoGastoAdmin(admin.ModelAdmin):
    list_display = ('gasto', 'cobrable')
    list_filter = ('cobrable',)
    ordering = ['gasto']

class TipoPagoAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
    ordering = ['nombre']

admin.site.register(Inquilino, InquilinoAdmin)
admin.site.register(Habitacion, HabitacionAdmin)
admin.site.register(Piso, PisoAdmin)
admin.site.register(Ingreso, IngresoAdmin)
admin.site.register(Gasto, GastoAdmin)
admin.site.register(TipoGasto, TipoGastoAdmin)
admin.site.register(TipoPago, TipoPagoAdmin)