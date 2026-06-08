from django.contrib import admin
from .models import SesionEntrenamiento, RegistroEjercicio, RegistroDeporte


# Register your models here.
admin.site.register(SesionEntrenamiento)
admin.site.register(RegistroEjercicio)
admin.site.register(RegistroDeporte)