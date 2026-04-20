from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, get_user_model
from django.contrib.auth.models import Group
from django.db import connection, transaction
from .forms import RegistroClienteForm

User = get_user_model()

def register_view(request):
    if request.method == 'POST':
        form = RegistroClienteForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            email = d['email'].lower()

            
            if User.objects.filter(email__iexact=email).exists():
                form.add_error('email', 'Este email ya está registrado. Inicia sesión.')
                return render(request, 'auth/register.html', {'form': form})

            try:
                with transaction.atomic():
                    with connection.cursor() as c:
                        
                        c.execute("""
                            SET NOCOUNT ON;
                            EXEC dbo.sp_registrar_cliente
                                 @nombre     = %s,
                                 @email      = %s,
                                 @telefono   = %s,
                                 @direccion  = %s,
                                 @tipo_doc   = %s,
                                 @numero_doc = %s;
                        """, [
                            d['nombre_completo'], email, d.get('telefono') or '',
                            d.get('direccion') or '', d['tipo_documento'], d['numero_documento']
                        ])

                       
                        c.execute("SELECT cliente_id FROM Clientes WHERE email=%s", [email])
                        row = c.fetchone()
                        if not row:
                            raise ValueError("No se pudo obtener el cliente_id después del registro.")
                        cliente_id = row[0]

                    
                    user = User.objects.create_user(
                        username=email, email=email, password=d['password1'],
                        first_name=d['nombre_completo']
                    )
                    
                    grupo, _ = Group.objects.get_or_create(name='Cliente')
                    user.groups.add(grupo)

                    from cuentas.models import Perfil
                    from clientes.models import Cliente
                    perfil, _ = Perfil.objects.get_or_create(user=user)
                    perfil.cliente = Cliente(cliente_id=cliente_id)
                    perfil.save()

                
                login(request, user)
                messages.success(request, "Cuenta creada. ¡Bienvenido!")
                return redirect('redirect')

            except Exception as e:
                form.add_error(None, f"Error al registrar: {e}")

    else:
        form = RegistroClienteForm()

    return render(request, 'auth/register.html', {'form': form})