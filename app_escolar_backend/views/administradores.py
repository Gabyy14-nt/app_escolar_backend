from django.db.models import *
from django.db import transaction
from app_escolar_backend.serializers import UserSerializer
from app_escolar_backend.serializers import *
from app_escolar_backend.models import *
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth.models import Group
from app_escolar_backend.views.comun import CAMPOS_USUARIO, respuesta_faltantes, mayusculas

ROL = "administrador"

class AdminAll(generics.CreateAPIView):
    #Esta función es esencial para todo donde se requiera autorización de inicio de sesión (token)
    permission_classes = (permissions.IsAuthenticated,)
    # Invocamos la petición GET para obtener todos los administradores
    def get(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(user__is_active = True).order_by("id")
        lista = AdminSerializer(admin, many=True).data
        return Response(lista, 200)

class AdminView(generics.CreateAPIView):
    # Permisos por método (sobresecribe el comportamiento default)
    # Verifica que el usuario esté autenticado para las peticiones GET, PUT y DELETE
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [] # POST no requiere autenticación

    # Obtener un administrador específico por su ID
    def get(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(id=request.GET.get("id"), user__is_active=True).first()
        if not admin:
            return Response({"message": "Administrador no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        serializer = AdminSerializer(admin)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # Registrar nuevo usuario
    @transaction.atomic
    def post(self, request, *args, **kwargs):

        # Serializamos los datos de autenticación del administrador para volverlo de nuevo JSON
        user = UserSerializer(data=request.data)
        
        if user.is_valid():
            error = respuesta_faltantes(request.data, CAMPOS_USUARIO)
            if error:
                return error
            #Grabar datos del usuario --- esto va en la tabla authUser
            # role = request.data['rol']
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']

            # Valida si existe el usuario o bien el email registrado
            existing_user = User.objects.filter(email=email).first()

            if existing_user:
                return Response({"message":"Usuario "+email+", ya está registrado"},400)

            # función para mandar a registrar a la BD
            user = User.objects.create( username = email,
                                        email = email,
                                        first_name = first_name,
                                        last_name = last_name,
                                        is_active = 1)


            user.save()
            # Cifrar la contraseña
            user.set_password(password)
            user.save()

            # Se guardan en la BD el tipo de rol -> administrador
            # role = "administrador"
            group, created = Group.objects.get_or_create(name=ROL)
            group.user_set.add(user)
            user.save()

            # Almacenar los datos adicionales del administrador 
            admin = Administradores.objects.create(user=user,
                                                clave_admin = request.data['clave_admin'],
                                                telefono = request.data['telefono'],
                                                rfc = request.data['rfc'].upper(),
                                                edad = request.data['edad'],
                                                ocupacion = request.data['ocupacion']
                                                )
            admin.save()
            
            return Response({"Administrador creado correctamente": admin.id }, 201)
                
        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)

    # Actualizar datos de un administrador (PUT)
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        admin = Administradores.objects.filter(id=request.data.get("id"), user__is_active=True).first()
        if not admin:
            return Response({"message": "Administrador no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        # Actualizar los campos del usuario (el email y la contraseña no se modifican)
        user = admin.user
        user.first_name = request.data.get("first_name", user.first_name)
        user.last_name = request.data.get("last_name", user.last_name)
        user.save()

        # Actualizar los campos del administrador
        admin.clave_admin = request.data.get("clave_admin", admin.clave_admin)
        admin.telefono = request.data.get("telefono", admin.telefono)
        if request.data.get("rfc"):
            admin.rfc = request.data["rfc"].upper()
        admin.edad = request.data.get("edad", admin.edad)
        admin.ocupacion = request.data.get("ocupacion", admin.ocupacion)
        admin.save()

        return Response({"message": "Administrador actualizado correctamente"}, status=status.HTTP_200_OK)

    # "Eliminar" un administrador: solo se desactiva el usuario (is_active = False)
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        admin_id = request.GET.get("id") or request.data.get("id")
        admin = Administradores.objects.filter(id=admin_id, user__is_active=True).first()
        if not admin:
            return Response({"message": "Administrador no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        try:
            admin.user.is_active = False
            admin.user.save()
            return Response({"details": "Administrador desactivado"}, 200)
        except Exception as e:
            return Response({"details": "Error al desactivar administrador"}, 400)