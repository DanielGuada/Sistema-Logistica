from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('redirect')
        else:
            return render(request, 'auth/login.html', {
                'error': 'Credenciales incorrectas'
            })

    return render(request, 'auth/login.html')