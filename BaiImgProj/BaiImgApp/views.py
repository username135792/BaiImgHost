from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import FileUpload
import os

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')

def can_upload(request):
    if request.user.is_authenticated:
        return True
    ip = get_client_ip(request)
    today = timezone.now().date()
    count = FileUpload.objects.filter(ip_address=ip, uploaded_at__date=today).count()
    return count < 1

def home(request):
    if request.method == 'POST':
        if not can_upload(request):
            messages.error(request, 'Unauthorized users can only upload 1 file per day.')
            return redirect('home')
        
        if 'file' in request.FILES:
            file = request.FILES['file']
            ip = get_client_ip(request)
            user = request.user if request.user.is_authenticated else None
            FileUpload.objects.create(file=file, user=user, ip_address=ip)
            messages.success(request, 'File uploaded successfully!')
            return redirect('home')
    
    recent_files = FileUpload.objects.all().order_by('-uploaded_at')[:10]
    return render(request, 'uploads/home.html', {'files': recent_files})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'uploads/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, 'Invalid credentials')
    return render(request, 'uploads/login.html')

def user_logout(request):
    logout(request)
    return redirect('home')

@login_required
def profile(request):
    uploads = FileUpload.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'uploads/profile.html', {'uploads': uploads})