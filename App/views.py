from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, Http404
from django import forms
from django.utils import timezone
from .models import ShortURL, Click
import random
import string
import qrcode
from io import BytesIO
import json

# -----------------------
# Internal helpers (from utils.py)
# -----------------------
def generate_short_code(length=6):
    """Generate a random short code"""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def create_qr_code(data):
    """Generate a QR code image from data"""
    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    return img

# -----------------------
# Form (from forms.py)
# -----------------------
class URLForm(forms.Form):
    url = forms.URLField(label="Original URL", widget=forms.URLInput(attrs={'class': 'form-control'}))
    custom_code = forms.CharField(
        label="Custom Short Code (Optional)",
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    expiry_days = forms.IntegerField(
        label="Expiry (Days, Optional)",
        required=False,
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

# -----------------------
# Views
# -----------------------
def home(request):
    """Home page with form to shorten URL"""
    if request.method == 'POST':
        form = URLForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data['url']
            custom_code = form.cleaned_data.get('custom_code')
            expiry_days = form.cleaned_data.get('expiry_days')

            code = custom_code if custom_code else generate_short_code()

            expiry_date = None
            if expiry_days:
                expiry_date = timezone.now() + timezone.timedelta(days=expiry_days)

            short_url = ShortURL.objects.create(
                original_url=url,
                short_code=code,
                expiry_date=expiry_date
            )

            return redirect('stats', code=short_url.short_code)
    else:
        form = URLForm()

    recent_urls = ShortURL.objects.order_by('-created_at')[:10]
    return render(request, 'home.html', {'form': form, 'recent_links': recent_urls})

def redirect_short(request, code):
    """Redirect to original URL if code exists and not expired"""
    short_url = get_object_or_404(ShortURL, short_code=code)

    if short_url.expiry_date and short_url.expiry_date < timezone.now():
        raise Http404("This link has expired.")

    short_url.clicks += 1
    short_url.save()
    return redirect(short_url.original_url)

def stats_view(request, code):
    """Show statistics about a short link"""
    short_url = get_object_or_404(ShortURL, short_code=code)
    return render(request, 'stats.html', {'link': short_url})

def qr_code_view(request, code):
    """Generate and serve QR code for the short link"""
    short_url = get_object_or_404(ShortURL, short_code=code)
    img = create_qr_code(request.build_absolute_uri(f'/{short_url.short_code}'))
    response = HttpResponse(content_type="image/png")
    img.save(response, "PNG")
    return response

def api_shorten(request):
    """API endpoint to shorten URL"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            url = data['url']
            custom_code = data.get('custom_code')
            expiry_days = data.get('expiry_days')

            code = custom_code if custom_code else generate_short_code()

            expiry_date = None
            if expiry_days:
                expiry_date = timezone.now() + timezone.timedelta(days=expiry_days)

            short_url = ShortURL.objects.create(
                original_url=url,
                short_code=code,
                expiry_date=expiry_date
            )

            return JsonResponse({
                'short_url': request.build_absolute_uri(f'/{short_url.short_code}'),
                'code': code
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Only POST allowed'}, status=405)
