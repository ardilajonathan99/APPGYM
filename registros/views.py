from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import SesionEntrenamiento
import calendar
from datetime import datetime
from .forms import SesionForm, EjercicioForm, DeporteForm, RegistroEjercicio,RegistroDeporte

@login_required
def calendario_view(request):
    # 1. Obtener el mes y año actual (o los que vengan por parámetro)
    hoy = datetime.now()
    año = int(request.GET.get('year', hoy.year))
    mes = int(request.GET.get('month', hoy.month))
    
    # 2. Obtener la matriz de días del mes usando el módulo de Python
    # [0, 0, 1, 2, 3...] donde 0 representa días del mes anterior/siguiente en esa semana
    cal = calendar.Calendar(firstweekday=6) # Inicia en Domingo
    dias_del_mes = cal.itermonthdays(año, mes)
    
    # 3. Consultar los entrenamientos del usuario en este mes específico
    entrenamientos = SesionEntrenamiento.objects.filter(
        usuario=request.user,
        fecha__year=año,
        fecha__month=mes
    )
    
    entrenamientos_dias = [sesion.fecha.day for sesion in entrenamientos]
    
    # 4. Datos de navegación para los botones de "Mes Anterior" y "Mes Siguiente"
    mes_anterior = mes - 1 if mes > 1 else 12
    año_anterior = año if mes > 1 else año - 1
    mes_siguiente = mes + 1 if mes < 12 else 1
    año_siguiente = año if mes < 12 else año + 1
    
    nombre_mes = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", 
                  "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"][mes - 1]

    context = {
        'dias': list(dias_del_mes),
        'mes': mes,
        'año': año,
        'nombre_mes': nombre_mes,
        'entrenamientos_dias': entrenamientos_dias,
        'nav': {
            'ant_mes': mes_anterior, 'ant_año': año_anterior,
            'sig_mes': mes_siguiente, 'sig_año': año_siguiente
        }
    }
    
    return render(request, 'registros/calendario.html', context)


@login_required
def detalle_dia_view(request, fecha_seleccionada):
    # Convertimos el texto 'YYYY-MM-DD' a un objeto de fecha real
    fecha_obj = datetime.strptime(fecha_seleccionada, '%Y-%m-%d').date()
    
    # Buscamos si hay entrenamientos registrados para este usuario en esta fecha
    entrenamientos = SesionEntrenamiento.objects.filter(
        usuario=request.user, 
        fecha=fecha_obj
    )
    
    context = {
        'fecha': fecha_obj,
        'fecha_str': fecha_seleccionada,
        'entrenamientos': entrenamientos,
    }
    
    return render(request, 'registros/detalle_dia.html', context)

from .forms import SesionForm, EjercicioForm

@login_required
@login_required
def registrar_gym_view(request, fecha_seleccionada):
    fecha_obj = datetime.strptime(fecha_seleccionada, '%Y-%m-%d').date()
    
    # 1. Buscamos si ya existe una sesión de GYM en esta fecha para agrupar
    sesion_existente = SesionEntrenamiento.objects.filter(
        usuario=request.user,
        fecha=fecha_obj,
        tipo='GYM'
    ).first()
    
    if request.method == 'POST':
        # Si ya existe, le pasamos la "instance" para que la actualice en lugar de crear otra
        if sesion_existente:
            sesion_form = SesionForm(request.POST, instance=sesion_existente)
        else:
            sesion_form = SesionForm(request.POST)
            
        ejercicio_form = EjercicioForm(request.POST)
        
        if sesion_form.is_valid() and ejercicio_form.is_valid():
            # Guardamos o actualizamos la sesión principal
            sesion = sesion_form.save(commit=False)
            sesion.usuario = request.user
            sesion.fecha = fecha_obj
            sesion.tipo = 'GYM'
            sesion.save()
            
            # Guardamos el nuevo ejercicio y lo atamos a esta sesión única
            ejercicio = ejercicio_form.save(commit=False)
            ejercicio.sesion = sesion
            ejercicio.save()
            
            return redirect('detalle_dia', fecha_seleccionada=fecha_seleccionada)
    else:
        # Si ya existe, precargamos las notas que hayas escrito antes
        if sesion_existente:
            sesion_form = SesionForm(instance=sesion_existente)
        else:
            sesion_form = SesionForm()
            
        ejercicio_form = EjercicioForm()

    return render(request, 'registros/registrar_gym.html', {
        'sesion_form': sesion_form,
        'ejercicio_form': ejercicio_form,
        'fecha': fecha_obj
    })
@login_required
def registrar_deporte_view(request, fecha_seleccionada):
    fecha_obj = datetime.strptime(fecha_seleccionada, '%Y-%m-%d').date()
    
    if request.method == 'POST':
        sesion_form = SesionForm(request.POST)
        deporte_form = DeporteForm(request.POST)
        
        if sesion_form.is_valid() and deporte_form.is_valid():
            # Guardamos la sesión como tipo 'DEP'
            sesion = sesion_form.save(commit=False)
            sesion.usuario = request.user
            sesion.fecha = fecha_obj
            sesion.tipo = 'DEP'
            sesion.save()
            
            # Guardamos el deporte unido a esa sesión
            deporte = deporte_form.save(commit=False)
            deporte.sesion = sesion
            deporte.save()
            
            return redirect('detalle_dia', fecha_seleccionada=fecha_seleccionada)
    else:
        sesion_form = SesionForm()
        deporte_form = DeporteForm()

    return render(request, 'registros/registrar_deporte.html', {
        'sesion_form': sesion_form,
        'deporte_form': deporte_form,
        'fecha': fecha_obj
    })
@login_required
def dashboard_view(request):
    # --- 1. DATOS BÁSICOS ---
    total_gym = SesionEntrenamiento.objects.filter(usuario=request.user, tipo='GYM').count()
    total_dep = SesionEntrenamiento.objects.filter(usuario=request.user, tipo='DEP').count()
    
    # --- 2. ANÁLISIS DE VOLUMEN (GIMNASIO) ---
    # Obtenemos todos los ejercicios para calcular el volumen total por sesión
    ejercicios = RegistroEjercicio.objects.filter(sesion__usuario=request.user).order_by('sesion__fecha')
    
    fechas_volumen = []
    datos_volumen = []
    
    for ej in ejercicios:
        fecha_str = ej.sesion.fecha.strftime('%d/%m')
        volumen_ejercicio = 0
        try:
            # Convertimos "12,10,8" y "80,85,90" en listas de números
            reps = [int(r.strip()) for r in ej.repeticiones.split(',') if r.strip().isdigit()]
            pesos = [float(p.strip()) for p in ej.peso_kg.split(',') if p.replace('.','',1).strip().isdigit()]
            
            # Multiplicamos Reps x Peso de cada serie
            for r, p in zip(reps, pesos):
                volumen_ejercicio += (r * p)
        except Exception:
            pass # Si hay un error de tipeo, lo ignoramos para la gráfica
            
        if fecha_str not in fechas_volumen:
            fechas_volumen.append(fecha_str)
            datos_volumen.append(volumen_ejercicio)
        else:
            # Si hay varios ejercicios el mismo día, sumamos el volumen
            idx = fechas_volumen.index(fecha_str)
            datos_volumen[idx] += volumen_ejercicio

    # --- 3. ANÁLISIS DE CARDIO (DEPORTES) ---
    deportes = RegistroDeporte.objects.filter(sesion__usuario=request.user).order_by('sesion__fecha')
    fechas_cardio = []
    minutos_cardio = []
    
    for dep in deportes:
        fecha_str = dep.sesion.fecha.strftime('%d/%m')
        if fecha_str not in fechas_cardio:
            fechas_cardio.append(fecha_str)
            minutos_cardio.append(dep.duracion_minutos)
        else:
            idx = fechas_cardio.index(fecha_str)
            minutos_cardio[idx] += dep.duracion_minutos

    datos_radar = [
        RegistroEjercicio.objects.filter(sesion__usuario=request.user, grupo_muscular='PECHO').count(),
        RegistroEjercicio.objects.filter(sesion__usuario=request.user, grupo_muscular='ESPALDA').count(),
        RegistroEjercicio.objects.filter(sesion__usuario=request.user, grupo_muscular='PIERNA').count(),
        RegistroEjercicio.objects.filter(sesion__usuario=request.user, grupo_muscular='HOMBRO').count(),
        RegistroEjercicio.objects.filter(sesion__usuario=request.user, grupo_muscular='BRAZO').count(),
        RegistroEjercicio.objects.filter(sesion__usuario=request.user, grupo_muscular='CORE').count(),
    ]
    # --- 4. CONTEXTO PARA EL HTML ---
    context = {
        'total_gym': total_gym,
        'total_dep': total_dep,
        'grafica_volumen': {'labels': fechas_volumen, 'data': datos_volumen},
        'grafica_cardio': {'labels': fechas_cardio, 'data': minutos_cardio},
        'datos_radar': datos_radar, # <--- Enviamos los datos reales del radar
        'total_sesiones': total_gym + total_dep
    }
    
    return render(request, 'registros/dashboard.html', context)