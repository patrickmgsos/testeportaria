from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import GateUser, PresenceRecord
from .forms import ManualAuthForm
try:
    import face_recognition
except Exception:
    face_recognition = None
import numpy as np
from django.conf import settings
import base64
import io
from PIL import Image
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
import requests
from django.conf import settings
from django.utils import timezone


def home(request):
    if request.user.is_authenticated:
        return redirect('gate:register')
    return redirect('gate:login')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('gate:register')
        else:
            return render(request, 'gate/login.html', {'error': 'Credenciais inválidas'})
    return render(request, 'gate/login.html')


def logout_view(request):
    logout(request)
    return redirect('gate:login')


@login_required
def register_presence(request):
    # page that captures an image and sends to /register/ via AJAX
    return render(request, 'gate/register.html')


@csrf_exempt
def manual_register(request):
    # fallback manual user/pass register
    if request.method == 'POST':
        form = ManualAuthForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            t = form.cleaned_data['type']
            user = authenticate(request, username=username, password=password)
            recognized = False
            gateuser = None
            if user:
                try:
                    gateuser = GateUser.objects.get(user=user)
                except GateUser.DoesNotExist:
                    gateuser = None
            record = PresenceRecord.objects.create(
                user=gateuser,
                manual_username=username,
                type=t,
                recognized=recognized,
            )
            return JsonResponse({'status': 'ok'})
        return JsonResponse({'status': 'error', 'errors': form.errors})
    return JsonResponse({'status': 'method_not_allowed'}, status=405)


@csrf_exempt
def face_register_api(request):
    # expects JSON {image: base64, type: 'IN'|'OUT'}
    if request.method != 'POST':
        return JsonResponse({'status': 'method_not_allowed'}, status=405)
    try:
        rec_type = request.POST.get('type') or request.GET.get('type') or 'IN'
        # If a face service is configured, proxy the image to it
        if settings.FACE_SERVICE_URL:
            # forward the form data (works with base64 dataURL or file)
            res = requests.post(settings.FACE_SERVICE_URL.rstrip('/') + '/recognize', data=request.POST, files=request.FILES, timeout=5)
            j = res.json()
            if j.get('status') == 'ok':
                username = j.get('user')
                try:
                    gu = GateUser.objects.get(user__username=username)
                except GateUser.DoesNotExist:
                    gu = None
                PresenceRecord.objects.create(user=gu, type=rec_type, recognized=True)
                return JsonResponse({'status': 'ok', 'user': username})
            return JsonResponse({'status': j.get('status', 'error'), 'detail': j})

        # fallback to local processing
        if face_recognition is None:
            return JsonResponse({'status': 'error', 'message': 'face_recognition library not available; set FACE_SERVICE_URL or install face-recognition/dlib on this host'})
        data = request.POST or request.body
        img_b64 = request.POST.get('image') or request.GET.get('image')
        if not img_b64:
            return JsonResponse({'status': 'error', 'message': 'no image'})
        header, encoded = img_b64.split(',', 1) if ',' in img_b64 else (None, img_b64)
        img_data = base64.b64decode(encoded)
        img = Image.open(io.BytesIO(img_data))
        arr = np.array(img)
        unknown_encoding = face_recognition.face_encodings(arr)
        if not unknown_encoding:
            return JsonResponse({'status': 'no_face'})
        unknown_encoding = unknown_encoding[0]
        for gu in GateUser.objects.exclude(face_encoding__isnull=True):
            known = np.frombuffer(gu.face_encoding, dtype=np.float64)
            matches = face_recognition.compare_faces([known], unknown_encoding, tolerance=0.5)
            if matches[0]:
                record = PresenceRecord.objects.create(user=gu, type=rec_type, recognized=True)
                return JsonResponse({'status': 'ok', 'user': gu.user.username})
        return JsonResponse({'status': 'unrecognized'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


def sync_placeholder(request):
    """Placeholder endpoint for synchronization with central server.

    In offline mode this can be left unused. A separate sync script should
    POST local records to the central server when connectivity is available.
    """
    return JsonResponse({'status': 'ok', 'message': 'sync not implemented'})


@login_required
@require_http_methods(['GET', 'POST'])
def onboard(request):
    """Página para registrar a face do usuário autenticado (onboarding).

    - GET: mostra a página para capturar a foto
    - POST: recebe image (base64) e salva encoding em GateUser.face_encoding
    """
    try:
        gateuser = GateUser.objects.get(user=request.user)
    except GateUser.DoesNotExist:
        return render(request, 'gate/onboard.html', {'error': 'GateUser não encontrado'})

    if request.method == 'POST':
        img_b64 = request.POST.get('image')
        if not img_b64:
            return JsonResponse({'status': 'error', 'message': 'no image'}, status=400)
        # If a face service is configured, forward to it for registration
        if settings.FACE_SERVICE_URL:
            res = requests.post(settings.FACE_SERVICE_URL.rstrip('/') + '/register', data={'username': request.user.username, 'image': img_b64}, timeout=5)
            j = res.json()
            if j.get('status') == 'ok':
                return JsonResponse({'status': 'ok'})
            return JsonResponse({'status': 'error', 'detail': j}, status=400)

        header, encoded = img_b64.split(',', 1) if ',' in img_b64 else (None, img_b64)
        img_data = base64.b64decode(encoded)
        img = Image.open(io.BytesIO(img_data))
        arr = np.array(img)
        encs = face_recognition.face_encodings(arr)
        if not encs:
            return JsonResponse({'status': 'no_face'}, status=400)
        enc = encs[0]
        gateuser.face_encoding = enc.tobytes()
        gateuser.save()
        return JsonResponse({'status': 'ok'})

    return render(request, 'gate/onboard.html')
