from django.db import models

# Create your models here.
from django.db import models

class Drawing(models.Model):
    image = models.ImageField(upload_to="drawings/")
    created_at = models.DateTimeField(auto_now_add=True)
