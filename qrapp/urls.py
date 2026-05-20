from django.urls import path
from .views import dashboard, public_card, track_click, link_click_list, delete_product_image, delete_pdf, delete_product_image_bulk, delete_pdf_bulk, ajax_save_card

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('card/<int:card_id>/', public_card, name='public_card'),
    path('click/<int:card_id>/', track_click, name='track_click'),
    path('link-clicks/', link_click_list, name='link_click_list'),
    path('delete-image/<int:image_id>/', delete_product_image, name='delete_product_image'),
    path('delete-pdf/<int:pdf_id>/', delete_pdf, name='delete_pdf'),
    path('delete-images-bulk/', delete_product_image_bulk, name='delete_product_image_bulk'),
    path('delete-pdfs-bulk/', delete_pdf_bulk, name='delete_pdf_bulk'),
    path("ajax/save/", ajax_save_card, name="ajax_save_card"),

]
