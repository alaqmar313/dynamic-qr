from django.db import models
from django.contrib.auth.models import User

class QRCard(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    # Basic info
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20)
    email = models.EmailField()
    brandname = models.CharField(max_length=100)
    address = models.TextField()

    # Links
    website = models.URLField(blank=True)
    instagram_link = models.URLField(blank=True)
    facebook_link = models.URLField(blank=True)
    whatsappnumber = models.CharField(max_length=20, blank=True)
    linkedin = models.URLField(blank=True)
    twitter = models.URLField(blank=True)
    googlemap_link = models.URLField(blank=True)

    # Uploads
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)

    # Styling
    font_color = models.CharField(max_length=20, default="#000000")
    bg_color = models.CharField(max_length=20, default="#ffffff")
    THEME_CHOICES = [
        ('light', 'Light'),
        ('dark', 'Dark'),
        ('business', 'Business'),
        ('gradient', 'Gradient'),
    ]

    theme = models.CharField(
            max_length=20,
            choices=THEME_CHOICES,
            default='light'
    )
    
    font_family = models.CharField(
        max_length=100,
        default="Poppins"
    )


    # Analytics
    total_scans = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    extra_fields = models.JSONField(default=dict, blank=True)
    bg_style = models.TextField(default="default")

    def __str__(self):
        return self.brandname

class ProductImage(models.Model):
    card = models.ForeignKey(
        QRCard,
        on_delete=models.CASCADE,
        related_name='product_images'
    )
    image = models.ImageField(upload_to='products/')

    def __str__(self):
        return f"Image for {self.card.brandname}"

class CardPDF(models.Model):
    card = models.ForeignKey(
        QRCard,
        on_delete=models.CASCADE,
        related_name='pdfs'
    )
    file = models.FileField(upload_to='pdfs/')
    title = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.title or self.file.name

    
class LinkClick(models.Model):
    card = models.ForeignKey(QRCard, on_delete=models.CASCADE, related_name='clicks')
    url = models.TextField()
    count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.url} ({self.count})"


