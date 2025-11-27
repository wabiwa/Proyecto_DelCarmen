from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Usuario, Producto, Post, Reseña, Direccion # <--- AGREGAMOS RESEÑA AQUÍ

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = Usuario 
        fields = ('username', 'email', 'first_name', 'last_name') 
        
    def save(self, commit=True):
        user = super().save(commit=False)
        user.rol = 'cliente'
        if commit:
            user.save()
        return user

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = Usuario
        fields = ('first_name', 'last_name', 'email')

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = '__all__'
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'precio': forms.NumberInput(attrs={'class': 'form-control'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'imagen': forms.FileInput(attrs={'class': 'form-control'}),
        }


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['titulo', 'contenido']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título de tu publicación'}),
            'contenido': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Comparte algo con la comunidad...'}),
        }

class ResenaForm(forms.ModelForm):
    class Meta:
        model = Reseña
        fields = ['calificacion', 'texto']
        widgets = {
            'calificacion': forms.Select(attrs={'class': 'form-select'}),
            'texto': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '¿Qué te pareció el producto?'}),
        }
        labels = {
            'calificacion': 'Puntuación (1-5)',
            'texto': 'Tu opinión'
        }

from .models import Usuario, Producto, Post, Reseña, Comentario 


class ComentarioForm(forms.ModelForm):
    class Meta:
        model = Comentario
        fields = ['texto']
        widgets = {
            'texto': forms.TextInput(attrs={
                'class': 'form-control form-control-sm', 
                'placeholder': 'Escribe una respuesta...'
            }),
        }
        labels = {
            'texto': ''
        }


class DireccionEnvioForm(forms.ModelForm):
    class Meta:
        model = Direccion
        fields = ['calle', 'comuna', 'region']
        widgets = {
            'calle': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Av. Principal 123'}),
            'comuna': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Providencia'}),
            'region': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Metropolitana'}),
        }
        labels = {
            'calle': 'Direccion (Calle y Numero)',
            'comuna': 'Comuna / Ciudad',
            'region': 'Region'
        }