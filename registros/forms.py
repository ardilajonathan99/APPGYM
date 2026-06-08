from django import forms
from .models import SesionEntrenamiento, RegistroEjercicio, RegistroDeporte

class SesionForm(forms.ModelForm):
    class Meta:
        model = SesionEntrenamiento
        fields = ['notas']
        widgets = {
            'notas': forms.Textarea(attrs={
                'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white focus:ring-2 focus:ring-indigo-500',
                'placeholder': '¿Cómo te sentiste hoy?',
                'rows': 3
            }),
        }

class EjercicioForm(forms.ModelForm):
    class Meta:
        model = RegistroEjercicio
        # Agregamos 'grupo_muscular' a los fields:
        fields = ['nombre_ejercicio', 'grupo_muscular', 'series', 'repeticiones', 'peso_kg', 'rpe']
        widgets = {
            'nombre_ejercicio': forms.TextInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Ej: Press de Banca'}),
            
            # NUEVO WIDGET para el selector desplegable:
            'grupo_muscular': forms.Select(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2'}),
            
            'series': forms.NumberInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Ej: 4'}),
            'repeticiones': forms.TextInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Ej: 12, 10, 8, 6'}),
            'peso_kg': forms.TextInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Ej: 80, 85, 90, 95'}),
            'rpe': forms.NumberInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Esfuerzo 1-10'}),
        }

class DeporteForm(forms.ModelForm):
    class Meta:
        model = RegistroDeporte
        fields = ['nombre_deporte', 'duracion_minutos', 'distancia_km']
        widgets = {
            'nombre_deporte': forms.TextInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Ej: Fútbol'}),
            'duracion_minutos': forms.NumberInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Ej: 90'}),
            'distancia_km': forms.NumberInput(attrs={'class': 'w-full bg-slate-700 border-none rounded-lg p-3 text-white mb-2', 'placeholder': 'Ej: 5.5 (Opcional)'}),
        }