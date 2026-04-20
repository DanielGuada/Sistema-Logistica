from django.shortcuts import render, redirect
from django.db import connection
from .forms import ClienteForm
from django.contrib.auth.decorators import login_required
from cuentas.decorators import rol_admin

@login_required
@rol_admin
def registrar_cliente(request):
    if request.method == "POST":
        form = ClienteForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            with connection.cursor() as cursor:
                cursor.callproc("sp_registrar_cliente", [
                    data['nombre_completo'],
                    data['email'],
                    data['telefono'],
                    data['direccion'],
                    data['tipo_documento'],
                    data['numero_documento']
                ])
            return redirect("admin:index")
    else:
        form = ClienteForm()

    return render(request, "clientes/registrar.html", {"form": form})