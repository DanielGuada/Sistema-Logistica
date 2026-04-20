from django.shortcuts import redirect

def rol_repartidor(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.groups.filter(name='Repartidor').exists():
            return view_func(request, *args, **kwargs)
        return redirect('/accounts/login/')
    return wrapper

def rol_cliente(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.groups.filter(name='Cliente').exists():
            return view_func(request, *args, **kwargs)
        return redirect('/accounts/login/')
    return wrapper

def rol_admin(view_func):
    def wrapper(request, *args, **kwargs):
        
        if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser or
                                              request.user.groups.filter(name='Administrador').exists()):
            return view_func(request, *args, **kwargs)
        return redirect('/accounts/login/')
    return wrapper
