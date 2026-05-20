from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.shortcuts import redirect
from .models import LinkClick
from .models import QRCard, ProductImage, CardPDF
from django.db.models import Sum
import json
from django.http import JsonResponse
from django.views.decorators.cache import never_cache

import qrcode
import os

def fix_url(url):
    if not url:
        return ""

    url = url.strip()   # ✅ REMOVE leading/trailing spaces

    if not url:
        return ""

    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    return url

THEMES = {
    'light': {
        'bg': '#ffffff',
        'text': '#000000',
    },
    'dark': {
        'bg': '#111827',
        'text': '#ffffff',
    },
    'business': {
        'bg': '#f8fafc',
        'text': '#1f2937',
    },
    'gradient': {
        'bg': '#7c3aed',   # fallback solid (gradient later)
        'text': '#ffffff',
    },
}

GOOGLE_FONTS = [
    "Poppins",
    "Roboto",
    "Montserrat",
    "Open Sans",
    "Lato",
    "Playfair Display",
    "Inter",
]


@login_required
def dashboard(request):
    # -------------------------------
    # ALWAYS INITIALIZE EVERYTHING
    # -------------------------------
    card = QRCard.objects.filter(user=request.user).first()
    qr_path = None
    total_link_clicks = 0
    extra = {"text": [], "number": [], "link": []}

    # -------------------------------
    # IF CARD EXISTS → LOAD DATA
    # -------------------------------
    if card:
        extra = card.extra_fields or {"text": [], "number": [], "link": []}
        total_link_clicks = (
            LinkClick.objects.filter(card=card)
            .aggregate(total=Sum("count"))["total"]
            or 0
        )
        
    # -------------------------------
    # HANDLE FORM SUBMIT
    # -------------------------------
    if request.method == "POST":
        if not card:
            card = QRCard.objects.create(user=request.user)

        # BASIC INFO
        card.name = request.POST.get("name")
        card.number = request.POST.get("number")
        card.email = request.POST.get("email")
        card.brandname = request.POST.get("brandname")
        card.address = request.POST.get("address")

        # LINKS
        card.website = fix_url(request.POST.get("website"))
        card.instagram_link = fix_url(request.POST.get("instagram_link"))
        card.facebook_link = fix_url(request.POST.get("facebook_link"))
        card.linkedin = fix_url(request.POST.get("linkedin"))
        card.twitter = fix_url(request.POST.get("twitter"))
        card.googlemap_link = fix_url(request.POST.get("googlemap_link"))
        card.whatsappnumber = request.POST.get("whatsappnumber")

        # STYLING
        card.font_color = request.POST.get("font_color")
        card.bg_color = request.POST.get("bg_color")
        selected_theme = request.POST.get('theme')
        selected_font = request.POST.get("font_family")
        card.bg_style = request.POST.get("bg_style", "default")

        if selected_font in GOOGLE_FONTS:
            card.font_family = selected_font


        if selected_theme in THEMES:
            card.theme = selected_theme
            card.bg_color = THEMES[selected_theme]['bg']
            card.font_color = THEMES[selected_theme]['text']

        # FILES
        if "logo" in request.FILES:
            card.logo = request.FILES["logo"]

        # SAVE CARD FIRST
        card.save()

        # -------------------------------
        # SAVE EXTRA DYNAMIC FIELDS
        # -------------------------------
        extra_text = request.POST.getlist("extra_text[]")
        extra_number = request.POST.getlist("extra_number[]")
        extra_link = request.POST.getlist("extra_link[]")

        card.extra_fields = {
            "text": [t for t in extra_text if t.strip()],
            "number": [n for n in extra_number if n.strip()],
            "link": [fix_url(l) for l in extra_link if l.strip()],
        }
        card.save()

        extra = card.extra_fields

        # -------------------------------
        # SAVE MULTIPLE PRODUCT IMAGES
        # -------------------------------
        uploaded_images = request.FILES.getlist("product_images")

        
        for img in uploaded_images:
            ProductImage.objects.create(card=card, image=img)
                # SAVE MULTIPLE PDFs
        for pdf in request.FILES.getlist("pdf_files"):
            CardPDF.objects.create(card=card, file=pdf)
        # -------------------------------
        # GENERATE QR
        # -------------------------------
        qr_data = request.build_absolute_uri(f"/dashboard/card/{card.id}/")
        qr_img = qrcode.make(qr_data)

        qr_filename = f"qr_{card.id}.png"
        qr_full_path = os.path.join(settings.MEDIA_ROOT, qr_filename)
        qr_img.save(qr_full_path)

        qr_path = qr_filename

        # UPDATE CLICK COUNT AFTER SAVE
        total_link_clicks = (
            LinkClick.objects.filter(card=card)
            .aggregate(total=Sum("count"))["total"]
            or 0
        )

    # -------------------------------
    # FINAL RENDER (SAFE)
    # -------------------------------
    return render(
        request,
        "qrapp/dashboard.html",
        {
            "card": card,
            "qr_path": qr_path,
            "extra": extra,
            "total_link_clicks": total_link_clicks,
            "google_fonts": GOOGLE_FONTS,
        },
    )

@never_cache
def public_card(request, card_id):
    card = get_object_or_404(QRCard, id=card_id)
    
    card.total_scans += 1
    card.save()

    response = render(request, 'qrapp/card.html', {'card': card})

    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response["Pragma"] = "no-cache"
    response["Expires"] = "0"
    
    return response
    
def track_click(request, card_id):
    url = request.GET.get('url')
    if not url:
        return redirect('/')

    card = get_object_or_404(QRCard, id=card_id)

    link, created = LinkClick.objects.get_or_create(
        card=card,
        url=url
    )
    link.count += 1
    link.save()

    return redirect(url)

@login_required
def link_click_list(request):
    card = QRCard.objects.filter(user=request.user).first()

    link_clicks = []
    if card:
        link_clicks = LinkClick.objects.filter(card=card)

    return render(request, 'qrapp/link_click_list.html', {
        'card': card,
        'link_clicks': link_clicks,
    })

@login_required
def delete_product_image(request, image_id):
    image = get_object_or_404(ProductImage, id=image_id)

    # security: only owner can delete
    if image.card.user != request.user:
        return redirect('dashboard')

    image.delete()
    return redirect('dashboard')


@login_required
def delete_pdf(request, pdf_id):
    pdf = get_object_or_404(CardPDF, id=pdf_id)

    # security: only owner can delete
    if pdf.card.user != request.user:
        return redirect('dashboard')

    pdf.delete()
    return redirect('dashboard')

@login_required
def delete_product_image_bulk(request):
    if request.method == "POST":
        data = json.loads(request.body)

        ids = data.get("ids", [])

        if ids:
            ProductImage.objects.filter(
                id__in=ids,
                card__user=request.user
            ).delete()

    return JsonResponse({"status": "ok"})


@login_required
def delete_pdf_bulk(request):
    if request.method == "POST":
        data = json.loads(request.body)
        ids = data.get("ids", [])

        CardPDF.objects.filter(
            id__in=ids,
            card__user=request.user
        ).delete()

    return JsonResponse({"status": "ok"})


@login_required
def ajax_save_card(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    card = QRCard.objects.filter(user=request.user).first()
    if not card:
        card = QRCard(user=request.user)

    # BASIC INFO
    card.name = request.POST.get("name")
    card.number = request.POST.get("number")
    card.email = request.POST.get("email")
    card.brandname = request.POST.get("brandname")
    card.address = request.POST.get("address")

    # LINKS
    card.website = fix_url(request.POST.get("website"))
    card.instagram_link = fix_url(request.POST.get("instagram_link"))
    card.facebook_link = fix_url(request.POST.get("facebook_link"))
    card.linkedin = fix_url(request.POST.get("linkedin"))
    card.twitter = fix_url(request.POST.get("twitter"))
    card.googlemap_link = fix_url(request.POST.get("googlemap_link"))
    card.whatsappnumber = request.POST.get("whatsappnumber")

    # STYLING
    card.bg_color = request.POST.get("bg_color")
    card.font_color = request.POST.get("font_color")
    card.font_family = request.POST.get("font_family")

    card.save()

    return JsonResponse({
        "status": "success",
        "message": "Saved successfully"
    })