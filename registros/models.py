from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone 

class SesionEntrenamiento(models.Model):
    TIPO_CHOICES = [
        ('GYM', 'Gimnasio / Fuerza'),
        ('DEP', 'Deporte / Cardio'),
    ]
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    fecha = models.DateField(default=timezone.now)
    tipo = models.CharField(max_length=3, choices=TIPO_CHOICES)
    notas = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.fecha} - {self.get_tipo_display()}"

class RegistroEjercicio(models.Model):
    sesion = models.ForeignKey(SesionEntrenamiento, on_delete=models.CASCADE, related_name='ejercicios')
    nombre_ejercicio = models.CharField(max_length=100)
    series = models.IntegerField()
    repeticiones = models.CharField(max_length=50, help_text="Ej: 12, 10, 8, 6")
    peso_kg = models.CharField(max_length=50, help_text="Ej: 80, 85, 90, 90")
    rpe = models.IntegerField(blank=True, null=True)

class RegistroDeporte(models.Model):
    sesion = models.ForeignKey(SesionEntrenamiento, on_delete=models.CASCADE, related_name='deportes')
    nombre_deporte = models.CharField(max_length=100)
    duracion_minutos = models.IntegerField()
    distancia_km = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)


class RegistroEjercicio(models.Model):
    # Opciones para el selector
    GRUPO_CHOICES = [
        ('PECHO', 'Pecho'),
        ('ESPALDA', 'Espalda'),
        ('PIERNA', 'Pierna'),
        ('HOMBRO', 'Hombro'),
        ('BRAZO', 'Brazo'),
        ('CORE', 'Core'),
    ]

    sesion = models.ForeignKey(SesionEntrenamiento, on_delete=models.CASCADE, related_name='ejercicios')
    nombre_ejercicio = models.CharField(max_length=100)
    
    # NUEVO CAMPO: Selector de grupo muscular
    grupo_muscular = models.CharField(max_length=10, choices=GRUPO_CHOICES, default='PECHO')
    
    series = models.IntegerField(help_text="Cantidad de series totales")
    repeticiones = models.CharField(max_length=50, help_text="Ej: 12, 10, 8, 6")
    peso_kg = models.CharField(max_length=50, help_text="Ej: 80, 85, 90, 90")
    rpe = models.IntegerField(blank=True, null=True)