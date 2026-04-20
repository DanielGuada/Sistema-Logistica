from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login

def rol_requerido(rol_permitido):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.is_authenticated and request.user.rol == rol_permitido:
                return view_func(request, *args, **kwargs)
            return redirect('/')
        return wrapper
    return decorator


def redireccion_por_rol(user):
    if user.rol == 'admin':
        return redirect('/admin/dashboard/')
    elif user.rol == 'cliente':
        return redirect('/cliente/dashboard/')
    elif user.rol == 'repartidor':
        return redirect('/repartidor/dashboard/')
    else:
        return redirect('/')


def login_view(request):
    if request.user.is_authenticated:
        return redireccion_por_rol(request.user)

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redireccion_por_rol(user)
        else:
            return render(request, 'auth/login.html', {
                'error': 'Credenciales incorrectas'
            })

    return render(request, 'auth/login.html')


@rol_requerido('admin')
def admin_dashboard(request):
    return render(request, 'admin/dashboard.html')


@rol_requerido('cliente')
def cliente_dashboard(request):
    return render(request, 'cliente/dashboard.html')


@rol_requerido('repartidor')
def repartidor_dashboard(request):
    return render(request, 'repartidor/dashboard.html')