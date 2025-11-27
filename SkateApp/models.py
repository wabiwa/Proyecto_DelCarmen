from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify

# ======================================================================
# GESTIÓN DE USUARIOS Y DIRECCIONES
# ======================================================================

# 1. Modelo Dirección 
class Direccion(models.Model):
    calle = models.CharField(max_length=255)
    comuna = models.CharField(max_length=100)
    region = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.calle}, {self.comuna}"

class Usuario(AbstractUser):
    direccion = models.OneToOneField(
        'Direccion', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='usuario_perfil'
    )

    ROL_CHOICES = [
        ('admin', 'Administrador'),
        ('cliente', 'Cliente'),
    ]

    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='cliente')

    def __str__(self):
        return self.username

# ======================================================================
# CATÁLOGO Y PRODUCTOS
# ======================================================================

# 3. Modelo Categoría 
class Categoria(models.Model):
    # db_index=True optimiza la búsqueda por nombre y slug (Punto 3.1.2.4 Rúbrica)
    nombre = models.CharField(max_length=100, db_index=True) 
    slug = models.SlugField(unique=True, blank=True, null=True, db_index=True)

    class Meta:
        verbose_name_plural = "Categorías"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre

# 4. Modelo Producto 
class Producto(models.Model):
    nombre = models.CharField(max_length=200, db_index=True) # Búsqueda optimizada
    
    # MODIFICADO: Ahora acepta 2 decimales para mayor formalidad
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    
    stock = models.IntegerField()
    descripcion = models.TextField()
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    
    # Relación ManyToMany para que un producto pueda tener varias categorías
    categorias = models.ManyToManyField(Categoria, related_name='productos')

    def __str__(self):
        return self.nombre

# ======================================================================
# VENTAS Y PEDIDOS
# ======================================================================

# 5. Modelo Pedido 
class Pedido(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('pagado', 'Pagado'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
    ]

    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='pedidos')
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    
    # MODIFICADO: También actualizamos el total para soportar centavos
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    # NUEVO: Campo para cumplir con la HU09 (Seguimiento de Pedidos)
    codigo_seguimiento = models.CharField(
        max_length=50, 
        blank=True, 
        null=True, 
        help_text="Código de Starken/Chilexpress para rastreo"
    )

    def __str__(self):
        return f"Pedido #{self.id} - {self.usuario.username}"

# 6. Modelo DetallePedido (Tabla intermedia para productos en un pedido)
class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.IntegerField(default=1)
    
    # MODIFICADO: El precio unitario histórico también debe tener decimales
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre}"

# ======================================================================
# COMUNIDAD Y CONTENIDO
# ======================================================================

# 7. Modelo Post (Para la comunidad) 
class Post(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, default='publicado')

    def __str__(self):
        return self.titulo

# 8. Modelo Reseña (Opiniones de productos - HU10)
class Reseña(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='reseñas')
    # Relación opcional con pedido para verificar "Compra verificada"
    pedido = models.ForeignKey(Pedido, on_delete=models.SET_NULL, null=True, blank=True)
    texto = models.TextField()
    calificacion = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reseña de {self.usuario} a {self.producto}"

# 9. NUEVO: Modelo Noticia (Para la sección de Noticias - HU13)
class Noticia(models.Model):
    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    imagen = models.ImageField(upload_to='noticias/', blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo
    

class Comentario(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comentarios')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    texto = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comentario de {self.usuario.username} en {self.post.titulo}"