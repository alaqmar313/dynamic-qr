from django.contrib import admin
from .models import QRCard, ProductImage, CardPDF

@admin.register(QRCard)
class QRCardAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'brandname',
        'name',
        'number',
        'email',
        'total_scans',
        'created_at',
    )
    search_fields = ('brandname', 'name', 'number', 'email')
    list_filter = ('created_at',)

admin.site.register(ProductImage)
admin.site.register(CardPDF)