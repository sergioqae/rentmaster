# main/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib.auth import logout
import calendar
import locale
from django.contrib import messages
from .models import *
from .forms import *


# Establecer la configuración regional a español
locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')

def home(request):
    return render(request, 'home.html')

def custom_logout(request):
    logout(request)
    return redirect('home')

@login_required
def user_pisos(request):
    pisos = Piso.objects.filter(propietario=request.user).order_by('nombre')
    return render(request, 'user_pisos.html', {'pisos': pisos, 'user': request.user})

@login_required
def piso_detail(request, piso_id):
    meses_todos = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
    piso = get_object_or_404(Piso, id=piso_id, propietario=request.user)
    habitaciones = Habitacion.objects.filter(piso=piso).order_by('letra')
    if habitaciones:
        habitaciones = Habitacion.objects.filter(piso=piso)
        alquiler_total = sum(h.precio_alquiler for h in habitaciones)
        piso.precio_alquiler = alquiler_total
        piso.save()
    ingresos = Ingreso.objects.filter(inquilino__habitacion__piso=piso).order_by('fecha_solicitud') | Ingreso.objects.filter(inquilino__piso=piso).order_by('fecha_solicitud')
    gastos = Gasto.objects.filter(piso=piso).order_by('fecha')
    inquilinos = Inquilino.objects.filter(piso=piso) | Inquilino.objects.filter(habitacion__piso=piso).order_by('habitacion__letra', 'nombre')
    mes_actual = calendar.month_name[timezone.now().month]
    mes_siguiente = calendar.month_name[timezone.now().month + 1] if timezone.now().month < 12 else 'enero'

    # Calcular el incremento de precio porcentual
    if piso.valor_compra > 0:
        incremento_porcentual = round(((piso.valor_actual - piso.valor_compra) / piso.valor_compra) * 100, 2)
    else:
        incremento_porcentual = 0

    # Calcular el porcentaje de beneficio anual
    if piso.valor_compra > 0:
        beneficio_anual = round((piso.precio_alquiler * 12 / piso.valor_compra) * 100, 2)
    else:
        beneficio_anual = 0

    return render(request, 'piso_detail.html', {
        'pisos': Piso.objects.filter(propietario=request.user).order_by('nombre'),
        'piso': piso,
        'habitaciones': habitaciones,
        'ingresos': ingresos,
        'gastos': gastos,
        'inquilinos': inquilinos,
        'meses': meses_todos,
        'anos': range(2020, timezone.now().year + 1),
        'mes_actual': mes_actual,
        'mes_siguiente': mes_siguiente,
        'anio_actual': timezone.now().year,
        'incremento_porcentual': incremento_porcentual,
        'beneficio_anual': beneficio_anual,
        'current_piso_id': piso.id
    })

def solicitar_alquiler_piso(request, piso_id):
    piso = get_object_or_404(Piso, id=piso_id, propietario=request.user)
    inquilino_pagador = Inquilino.objects.filter(piso=piso, pagador=True).first()

    if request.method == 'POST':
        form = SolicitarAlquilerPisoForm(request.POST)
        error_message = None
        if form.is_valid():
            precio_alquiler = form.cleaned_data['precio_alquiler']
            fecha_solicitud = form.cleaned_data['fecha_solicitud']
            if Ingreso.objects.filter(inquilino=inquilino_pagador, fecha_solicitud=fecha_solicitud, tipo='alquiler').exists():
                error_message = 'Ya existe un ingreso de alquiler para este mes y año.'

            if error_message:
                return render(request, 'solicitar_alquiler.html', {
                    'form': form,
                    'piso': piso,
                    'error_message': error_message
                })

            Ingreso.objects.create(
                inquilino=inquilino_pagador,
                tipo='alquiler',
                importe=precio_alquiler,
                fecha_solicitud=fecha_solicitud,
                pagado=False,
                fecha_pagado=None
            )
            return redirect('piso_detail', piso_id=piso.id)
    else:
        form = SolicitarAlquilerPisoForm(initial={'precio_alquiler': piso.precio_alquiler})

    return render(request, 'solicitar_alquiler.html', {'form': form, 'piso': piso})

@login_required
def solicitar_alquiler_habitaciones(request, piso_id):
    piso = get_object_or_404(Piso, id=piso_id, propietario=request.user)
    habitaciones = Habitacion.objects.filter(piso=piso)
    inquilinos = Inquilino.objects.filter(piso=piso) | Inquilino.objects.filter(habitacion__piso=piso)

    if request.method == 'POST':
        
        form = SolicitarAlquilerHabitacionesForm(request.POST)
        if form.is_valid():
            fecha_solicitud = form.cleaned_data['fecha_solicitud']
            error_message = None

            if Ingreso.objects.filter(inquilino__in=inquilinos, fecha_solicitud=fecha_solicitud, tipo='alquiler').exists():
                error_message = "Ya existe un ingreso de alquiler para este mes y año para estos inquilinos."
            
            if error_message:
                return render(request, 'solicitar_alquiler.html', {
                    'form': form,
                    'piso': piso,
                    'habitaciones': habitaciones,
                    'error_message': error_message
                })
        
            for habitacion in habitaciones:
                inquilino_pagador = habitacion.inquilino_set.filter(pagador=True).first()
                if inquilino_pagador:
                    importe = request.POST.get(f'importe_{habitacion.letra}', habitacion.precio_alquiler)
                    Ingreso.objects.create(
                        inquilino=inquilino_pagador,
                        tipo='alquiler',
                        importe=importe,
                        fecha_solicitud=fecha_solicitud,
                    )
            return redirect('piso_detail', piso_id=piso.id)

        else:
            form = SolicitarAlquilerHabitacionesForm()
            return render(request, 'solicitar_alquiler_habitaciones.html', {
                'piso': piso,
                'form': form,
            })
            
    else:
        form = SolicitarAlquilerHabitacionesForm()

    return render(request, 'solicitar_alquiler.html', {
        'form': form,
        'piso': piso,
        'habitaciones': habitaciones
    })    

@login_required
def confirmar_pago(request, ingreso_id):
    if request.method == 'POST':
        ingreso = get_object_or_404(Ingreso, id=request.POST.get('ingreso_id'))
        fecha_pago = request.POST.get('fecha_pago', timezone.now().date())
        ingreso.pagado = True
        ingreso.fecha_pagado = fecha_pago
        ingreso.save()
        if ingreso.inquilino.piso:
            return redirect('piso_detail', piso_id=ingreso.inquilino.piso.id)
        else:
            return redirect('piso_detail', piso_id=ingreso.inquilino.habitacion.piso.id)

def gasto_add(request, piso_id):
    piso = get_object_or_404(Piso, id=piso_id)
    if request.method == 'POST':
        form = GastoForm(request.POST)
        if form.is_valid():
            # Obtener los datos del formulario
            fecha = form.cleaned_data['fecha']
            tipo = form.cleaned_data['tipo']
            cobrable = TipoGasto.objects.get(gasto=tipo).cobrable
            descripcion = form.cleaned_data['descripcion']
            importe = form.cleaned_data['importe']

            # Comprobar si ya existe un gasto igual
            if Gasto.objects.filter(fecha=fecha, tipo=tipo, descripcion=descripcion, importe=importe, piso_id=piso_id).exists():
                messages.error(request, 'Ya existe un gasto con estos datos.')
            else:
                if cobrable:
                    gasto_por_dia = calcular_gasto_por_dia(fecha, importe)
                    inquilinos = Inquilino.objects.filter(piso=piso)
                    gasto_por_dia = asignar_inquilinos_a_dias(gasto_por_dia, inquilinos)
                    gasto_por_inquilino = calcular_gasto_por_inquilino(gasto_por_dia)
                    gasto_por_habitacion = calcular_gasto_por_habitacion(gasto_por_inquilino, inquilinos)
                    crear_ingresos_por_habitacion(gasto_por_habitacion, fecha)
                # Guardar el gasto en la base de datos
                Gasto.objects.create(
                    piso=piso,
                    tipo=tipo,
                    fecha=fecha,
                    importe=importe,
                    descripcion=descripcion
                )
                # gasto = form.save(commit=False)
                # gasto.piso_id = piso_id
                # gasto.save()
                return redirect('piso_detail', piso_id=piso_id)
    else:
        form = GastoForm()
    
    return render(request, 'gasto_add.html', {
        'pisos': Piso.objects.filter(propietario=request.user).order_by('nombre'),
        'form': form, 
        'piso': Piso.objects.get(id=piso_id)
    })

def inquilino_detail(request, inquilino_id):
    inquilino = get_object_or_404(Inquilino, id=inquilino_id)
    if request.method == 'POST':
        form = InquilinoForm(request.POST, instance=inquilino)
        if form.is_valid():
            form.save()
            if inquilino.habitacion:
                return redirect('piso_detail', piso_id=inquilino.habitacion.piso.id)
            else:
                return redirect('piso_detail', piso_id=inquilino.piso.id)
    else:
        form = InquilinoForm(instance=inquilino)
    return render(request, 'inquilino_detail.html', {'form': form, 'inquilino': inquilino})
def inquilino_delete(request, inquilino_id):
    inquilino = get_object_or_404(Inquilino, id=inquilino_id)
    piso_id = inquilino.habitacion.piso.id
    inquilino.delete()
    return redirect('piso_detail', piso_id=piso_id)

def habitacion_edit(request, piso_id, letra):
    habitacion = get_object_or_404(Habitacion, piso_id=piso_id, letra=letra)
    if request.method == 'POST':
        form = HabitacionForm(request.POST, instance=habitacion)
        if form.is_valid():
            form.save()
            return redirect('piso_detail', piso_id=habitacion.piso.id)
    else:
        form = HabitacionForm(instance=habitacion)
    return render(request, 'habitacion_edit.html', {'form': form, 'habitacion': habitacion})

@login_required
def ingreso_delete(request, ingreso_id):
    ingreso = get_object_or_404(Ingreso, id=ingreso_id)
    piso_id = ingreso.inquilino.habitacion.piso.id if ingreso.inquilino.habitacion else ingreso.inquilino.piso.id
    ingreso.delete()
    return redirect('piso_detail', piso_id=piso_id)

@login_required
def seleccion_mes_consumos(request, piso_id):
    piso = get_object_or_404(Piso, id=piso_id, propietario=request.user)
    if request.method == 'POST':
        form = SeleccionMesConsumosForm(request.POST)
        if form.is_valid():
            mes = form.cleaned_data['mes']
            mes_nombre = calendar.month_name[int(mes)]
            anio = form.cleaned_data['anio']
            return redirect('solicitar_consumos', piso_id=piso.id, mes=mes, anio=anio)
    else:
        form = SeleccionMesConsumosForm()
    return render(request, 'seleccion_mes_consumos.html', {'form': form, 'piso': piso})

def solicitar_consumos(request, piso_id, mes, anio):
    piso = get_object_or_404(Piso, id=piso_id, propietario=request.user)
    gastos = Gasto.objects.filter(piso=piso, fecha__year=anio, fecha__month=mes, tipo__cobrable=True)
    total_importe = sum(gasto.importe for gasto in gastos)

    # Calcular los días de ocupación y el precio correspondiente para cada inquilino
    inquilinos = Inquilino.objects.filter(habitacion__piso=piso)
    dias_totales = 0
    inquilinos_data = []

    for inquilino in inquilinos:
        habitacion = inquilino.habitacion
        fecha_inicio = max(inquilino.inicio_contrato, datetime(anio, mes, 1).date())
        fecha_fin = min(inquilino.fin_contrato or ((datetime(anio, mes, 1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)).date(), ((datetime(anio, mes, 1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)).date())
        dias_ocupacion = (fecha_fin - fecha_inicio).days + 1
        dias_totales += dias_ocupacion
        inquilinos_data.append({
            'habitacion': habitacion.letra,
            'nombre': inquilino.nombre,
            'dias_ocupacion': dias_ocupacion if dias_ocupacion > 0 else 0,
        })

    # Calcular el precio por inquilino
    for inquilino_data in inquilinos_data:
        inquilino_data['precio'] = (total_importe / dias_totales) * inquilino_data['dias_ocupacion']

    # Calcular el sumatorio de consumos por habitación
    consumos_por_habitacion = {}
    for inquilino_data in inquilinos_data:
        habitacion = inquilino_data['habitacion']
        if habitacion not in consumos_por_habitacion:
            consumos_por_habitacion[habitacion] = 0
        consumos_por_habitacion[habitacion] += inquilino_data['precio']

    return render(request, 'solicitar_consumos.html', {
        'piso': piso,
        'gastos': gastos,
        'total_importe': total_importe,
        'mes': mes,
        'mes_nombre': calendar.month_name[int(mes)],
        'anio': anio,
        'inquilinos_data': inquilinos_data,
        'consumos_por_habitacion': consumos_por_habitacion,
    })

def gasto_delete(request, id):
    gasto = get_object_or_404(Gasto, id=id)
    piso_id = gasto.piso.id  # Asumiendo que el modelo Gasto tiene una relación con Piso
    gasto.delete()
    messages.success(request, 'El gasto ha sido eliminado correctamente.')
    return redirect('piso_detail', piso_id=piso_id)

def confirmar_pago(request, ingreso_id):
    ingreso = get_object_or_404(Ingreso, id=ingreso_id)

    if request.method == 'POST':
        form = ConfirmarPagoForm(request.POST)
        if form.is_valid():
            ingreso.pagado = True
            ingreso.fecha_pagado = form.cleaned_data['fecha_pagado']
            ingreso.modo_pago = form.cleaned_data['modo_pago']
            ingreso.save()
            return redirect('piso_detail', piso_id=ingreso.inquilino.piso.id)
    else:
        form = ConfirmarPagoForm(initial={'fecha_pagado': timezone.now().date()})

    return render(request, 'confirmacion_pago.html', {'form': form, 'ingreso': ingreso})

def editar_piso(request, piso_id):
    piso = get_object_or_404(Piso, id=piso_id)

    if request.method == 'POST':
        form = EditarPisoForm(request.POST, instance=piso)
        if form.is_valid():
            form.save()
            messages.success(request, 'El piso ha sido actualizado correctamente.')
            return redirect('piso_detail', piso_id=piso.id)
    else:
        form = EditarPisoForm(instance=piso)

    return render(request, 'editar_piso.html', {'form': form, 'piso': piso})

def piso_amortizacion(request, piso_id):
    piso = get_object_or_404(Piso, id=piso_id)
    pisos = Piso.objects.filter(propietario=request.user).order_by('nombre')

    # Calcular los datos para la tabla de amortización
    fecha_compra = piso.fecha_compra
    anio_actual = datetime.now().year
    anios = range(fecha_compra.year, anio_actual + 1)

    amortizacion_data = []
    total_acumulado = piso.valor_compra
    for anio in anios:
        ingresos_totales = Ingreso.objects.filter(inquilino__piso=piso, fecha_solicitud__year=anio).aggregate(total=models.Sum('importe'))['total'] or 0
        gastos_totales = Gasto.objects.filter(piso=piso, fecha__year=anio).aggregate(total=models.Sum('importe'))['total'] or 0
        balance_anual = ingresos_totales - gastos_totales
        rentabilidad_tae = (balance_anual / piso.valor_compra) * 100 if piso.valor_compra > 0 else 0
        total_acumulado -= balance_anual

        amortizacion_data.append({
            'anio': anio,
            'ingresos_totales': ingresos_totales,
            'gastos_totales': gastos_totales,
            'balance_anual': balance_anual,
            'rentabilidad_tae': rentabilidad_tae,
            'total_acumulado': total_acumulado,
        })

    return render(request, 'piso_amortizacion.html', {
        'piso': piso,
        'pisos': pisos,
        'current_piso_id': piso.id,
        'amortizacion_data': amortizacion_data,
    })

from datetime import datetime, timedelta

def calcular_gasto_por_dia(fecha_factura, importe):
    dias_facturacion = 30
    fecha_inicio = fecha_factura - timedelta(days=dias_facturacion - 1)
    gasto_diario = importe / dias_facturacion

    gasto_por_dia = []
    for i in range(dias_facturacion):
        dia = fecha_inicio + timedelta(days=i)
        gasto_por_dia.append({
            "dia": dia.strftime("%d/%m/%Y"),
            "coste_total": gasto_diario,
            "inquilinos": []
        })
    print(gasto_por_dia)
    return gasto_por_dia

def asignar_inquilinos_a_dias(gasto_por_dia, inquilinos):
    for dia in gasto_por_dia:
        fecha_dia = datetime.strptime(dia["dia"], "%d/%m/%Y")
        for inquilino in inquilinos:
            if inquilino.inicio_contrato <= fecha_dia.date() <= (inquilino.fin_contrato or datetime.now().date()):
                dia["inquilinos"].append(inquilino.id)
    print(gasto_por_dia)
    return gasto_por_dia

def calcular_gasto_por_inquilino(gasto_por_dia):
    gasto_por_inquilino = {}
    for dia in gasto_por_dia:
        num_inquilinos = len(dia["inquilinos"])
        if num_inquilinos > 0:
            coste_por_inquilino = dia["coste_total"] / num_inquilinos
            for inquilino_id in dia["inquilinos"]:
                if inquilino_id not in gasto_por_inquilino:
                    gasto_por_inquilino[inquilino_id] = 0
                gasto_por_inquilino[inquilino_id] += coste_por_inquilino
    return gasto_por_inquilino

def calcular_gasto_por_habitacion(gasto_por_inquilino, inquilinos):
    gasto_por_habitacion = {}
    for inquilino in inquilinos:
        if inquilino.id in gasto_por_inquilino:
            habitacion_letra = inquilino.habitacion.letra
            if habitacion_letra not in gasto_por_habitacion:
                gasto_por_habitacion[habitacion_letra] = 0
            gasto_por_habitacion[habitacion_letra] += gasto_por_inquilino[inquilino.id]

    # Redondear los valores a un decimal
    for habitacion_letra in gasto_por_habitacion:
        gasto_por_habitacion[habitacion_letra] = round(gasto_por_habitacion[habitacion_letra], 1)
    
    return gasto_por_habitacion

def crear_ingresos_por_habitacion(gasto_por_habitacion, fecha_factura):
    for habitacion_letra, total in gasto_por_habitacion.items():
        habitacion = Habitacion.objects.get(letra=habitacion_letra)
        inquilino_pagador = Inquilino.objects.filter(habitacion=habitacion, pagador=True).first()
        if inquilino_pagador:
            Ingreso.objects.create(
                inquilino=inquilino_pagador,
                tipo='consumo',
                fecha_solicitud=fecha_factura,
                importe=total
            )

