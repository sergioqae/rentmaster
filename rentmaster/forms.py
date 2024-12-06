from django import forms
from .models import *
from datetime import datetime, timedelta

MESES = [
    (1, 'enero'), (2, 'febrero'), (3, 'marzo'), (4, 'abril'), 
    (5, 'mayo'), (6, 'junio'), (7, 'julio'), (8, 'agosto'), 
    (9, 'septiembre'), (10, 'octubre'), (11, 'noviembre'), (12, 'diciembre')
]

class ConfirmarPagoForm(forms.Form):
    fecha_pagado = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    modo_pago = forms.ModelChoiceField(queryset=TipoPago.objects.all().order_by('nombre'), widget=forms.Select(attrs={'class': 'form-control'}))

class SeleccionMesConsumosForm(forms.Form):
    mes = forms.ChoiceField(choices=MESES, label='Mes')
    anio = forms.ChoiceField(choices=[(i, i) for i in range(2020, datetime.now().year + 1)], label='Año')

    def __init__(self, *args, **kwargs):
        super(SeleccionMesConsumosForm, self).__init__(*args, **kwargs)
        self.fields['mes'].initial = datetime.now().month
        self.fields['anio'].initial = datetime.now().year

class SolicitarAlquilerPisoForm(forms.Form):
    fecha_solicitud = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    precio_alquiler = forms.DecimalField(max_digits=10, decimal_places=2)

    def __init__(self, *args, **kwargs):
        super(SolicitarAlquilerPisoForm, self).__init__(*args, **kwargs)
        # Calcular el primer día del mes siguiente
        today = datetime.today()
        first_day_next_month = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
        self.fields['fecha_solicitud'].initial = first_day_next_month.date()

class SolicitarAlquilerHabitacionesForm(forms.ModelForm):
    class Meta:
        model = Ingreso
        fields = ['fecha_solicitud']
        widgets = {
            'fecha_solicitud': forms.DateInput(attrs={'type': 'date'}),
            'fecha_pagado': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super(SolicitarAlquilerHabitacionesForm, self).__init__(*args, **kwargs)
        # Calcular el primer día del mes siguiente
        today = datetime.today()
        first_day_next_month = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
        self.fields['fecha_solicitud'].initial = first_day_next_month.date()

class GastoForm(forms.ModelForm):
    fecha = forms.DateField(
        initial=datetime.today().strftime('%Y-%m-%d'),  # Fecha actual por defecto
        widget=forms.DateInput(
            attrs={
                'type': 'date',
                'class': 'form-control',
                'placeholder': 'dd/mm/aaaa',
            }
        ),
        input_formats=['%Y-%m-%d']  # Formato de entrada para el widget de fecha
    )

    tipo = forms.ModelChoiceField(
        queryset=TipoGasto.objects.all().order_by('gasto'),
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un tipo de gasto"
    )

    class Meta:
        model = Gasto
        fields = ['fecha', 'tipo', 'descripcion', 'importe']
        widgets = {
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
            'importe': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class InquilinoForm(forms.ModelForm):
    class Meta:
        model = Inquilino
        fields = ['nombre', 'dni', 'fecha_nacimiento', 'pagador', 'inicio_contrato', 'fin_contrato', 'telefono', 'mail', 'datos_extra']

class HabitacionForm(forms.ModelForm):
    class Meta:
        model = Habitacion
        fields = ['precio_alquiler']
        widgets = {
            'precio_alquiler': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class EditarPisoForm(forms.ModelForm):
    class Meta:
        model = Piso
        fields = ['valor_actual', 'precio_alquiler']
        widgets = {
            'valor_actual': forms.NumberInput(attrs={'class': 'form-control'}),
            'precio_alquiler': forms.NumberInput(attrs={'class': 'form-control'}),
        }