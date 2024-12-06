from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class TipoPago(models.Model):
    nombre = models.CharField(max_length=20)

    def __str__(self):
        return self.nombre

class Piso(models.Model):
    propietario = models.ForeignKey(User, related_name='pisos', on_delete=models.CASCADE)
    nombre = models.CharField(max_length=100)
    direccion = models.CharField(max_length=255)
    piso = models.CharField(max_length=20)
    codigo_postal = models.PositiveIntegerField()
    poblacion = models.CharField(max_length=100)
    ciudad = models.CharField(max_length=100)
    metros = models.PositiveIntegerField()
    valor_compra = models.DecimalField(max_digits=10, decimal_places=2, blank=True, default=0)
    fecha_compra = models.DateField(default=None, blank=True, null=True)
    valor_actual = models.DecimalField(max_digits=10, decimal_places=2, blank=True, default=0)
    precio_alquiler = models.DecimalField(max_digits=10, decimal_places=2, blank=True, default=0)

    def __str__(self):
        return f'{self.nombre}'

class Habitacion(models.Model):
    piso = models.ForeignKey(Piso, null=True, related_name='habitaciones', on_delete=models.CASCADE)
    letra = models.CharField(primary_key=True, max_length=1, default='A', blank=True)
    metros = models.PositiveIntegerField()
    precio_alquiler = models.DecimalField(max_digits=10, decimal_places=2, blank=True, default=0)

    def __str__(self):
        return f'{self.piso}-{self.letra}'

class Inquilino(models.Model):
    piso = models.ForeignKey(Piso, null=True, blank=True, on_delete=models.SET_NULL)
    habitacion = models.ForeignKey(Habitacion, null=True, blank=True, on_delete=models.SET_NULL)
    nombre = models.CharField(max_length=100)
    dni = models.CharField(max_length=9)
    fecha_nacimiento = models.DateField()
    pagador = models.BooleanField(default=False)
    inicio_contrato = models.DateField()
    fin_contrato = models.DateField(null=True, blank=True)  # Puede ser nulo si el contrato sigue vigente
    telefono = models.CharField(max_length=15)
    mail = models.EmailField()
    datos_extra = models.TextField(blank=True, null=True)

    def __str__(self):
        return f'{self.nombre}'

class Ingreso(models.Model):
    TIPO_CHOICES = [
        ('alquiler', 'Alquiler'),
        ('consumos', 'Consumos'),
        ('adelanto', 'Adelanto'),
    ]
    inquilino = models.ForeignKey(Inquilino, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    importe = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_solicitud = models.DateField(default=timezone.now)
    pagado = models.BooleanField(default=False)
    fecha_pagado = models.DateField(null=True, blank=True)
    modo_pago = models.ForeignKey(TipoPago, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f'{self.inquilino.habitacion} - {self.tipo} - {self.importe}€'

class TipoGasto(models.Model):
    gasto = models.CharField(max_length=20)
    cobrable = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.gasto}'

class Gasto(models.Model):
    piso = models.ForeignKey(Piso, on_delete=models.CASCADE)
    tipo = models.ForeignKey(TipoGasto, on_delete=models.CASCADE, related_name='gastos', blank=True, null=True)
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    importe = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateField(default=timezone.now)

    def __str__(self):
        return f'{self.piso} - {self.tipo} - {self.importe}€'