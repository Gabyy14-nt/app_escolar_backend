from django.db import transaction
from django.contrib.auth.models import Group, User
from rest_framework import permissions, generics, status
from rest_framework.response import Response
from app_escolar_backend.serializers import UserSerializer, AlumnoSerializer
from app_escolar_backend.models import Alumnos


class AlumnosAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    #Obtener todos los alumnos
    # Necesita permisos de autenticación de usuario para poder acceder a la petición

    def get(self, request, *args, **kwargs):
        alumnos = Alumnos.objects.filter(user__is_active=True).order_by("id")
        lista = AlumnoSerializer(alumnos, many=True).data
        return Response(lista, 200)


class AlumnosView(generics.CreateAPIView):
    
    # Permisos por método (sobreescribe el comportamiento default)
    # Verifica que el usuario esté autenticado para las peticiones GET, PUT y DELETE
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [] # POST no requiere autenticación

    # Obtener un alumno específico por su ID
    def get(self, request, *args, **kwargs):
        alumno_id = request.GET.get("id") or request.query_params.get("id")
        alumno = Alumnos.objects.filter(id=alumno_id, user__is_active=True).first()
        if not alumno:
            return Response({"message": "Alumno no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        serializer = AlumnoSerializer(alumno)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    # Registrar nuevo alumno
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        
        # Serializamos los datos de autenticación del alumno para validarlos
        user = UserSerializer(data=request.data)
        
        if user.is_valid():
            # Datos del usuario --- esto va en la tabla auth_user
            role = request.data['rol']
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']

            # Valida si existe el usuario con ese correo
            existing_user = User.objects.filter(email=email).first()
            if existing_user:
                return Response({"message": "Usuario " + email + ", ya está registrado"}, 400)

            # Crea el usuario en la BD
            user = User.objects.create(
                username=email,
                email=email,
                first_name=first_name,
                last_name=last_name,
                is_active=1
            )
            # Cifra la contraseña
            user.set_password(password)
            user.save()

            # Se guarda el rol -> alumno
            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)

            # Almacenar los datos adicionales del alumno
            alumno = Alumnos.objects.create(
                user=user,
                matricula=request.data['matricula'],
                curp=request.data['curp'].upper(),
                rfc=request.data['rfc'].upper(),
                fecha_nacimiento=request.data['fecha_nacimiento'],
                edad=request.data['edad'],
                telefono=request.data['telefono'],
                ocupacion=request.data['ocupacion']
            )
            alumno.save()

            return Response({"Alumno creado correctamente": alumno.id}, 201)

        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)

    # Actualizar datos de un alumno específico por su ID (el email y la contraseña no se modifican)
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        alumno_id = request.data.get("id") or request.GET.get("id")
        alumno = Alumnos.objects.filter(id=alumno_id, user__is_active=True).first()
        if not alumno:
            return Response({"message": "Alumno no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        user = alumno.user
        user.first_name = request.data.get("first_name", user.first_name)
        user.last_name = request.data.get("last_name", user.last_name)
        user.save()

        alumno.matricula = request.data.get("matricula", alumno.matricula)
        # La fecha puede llegar como "2000-01-31" o como ISO ("2000-01-31T06:00:00.000Z"):
        # el campo es DateField, así que nos quedamos solo con "AAAA-MM-DD"
        if request.data.get("fecha_nacimiento"):
            alumno.fecha_nacimiento = str(request.data["fecha_nacimiento"])[:10]
        if request.data.get("curp"):
            alumno.curp = request.data["curp"].upper()
        if request.data.get("rfc"):
            alumno.rfc = request.data["rfc"].upper()
        alumno.edad = request.data.get("edad", alumno.edad)
        alumno.telefono = request.data.get("telefono", alumno.telefono)
        alumno.ocupacion = request.data.get("ocupacion", alumno.ocupacion)
        alumno.save()

        return Response({"message": "Alumno actualizado correctamente"}, status=status.HTTP_200_OK)

    # Eliminar un alumno específico por su ID (petición DELETE)
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        alumno_id = request.GET.get("id") or request.data.get("id")
        alumno = Alumnos.objects.filter(id=alumno_id).first()
        if not alumno:
            return Response({"message": "Alumno no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        try:
            # Al borrar el User se elimina en cascada su perfil de alumno
            alumno.user.delete()
            return Response({"details": "Alumno eliminado"}, status=status.HTTP_200_OK)
        except Exception:
            return Response({"details": "Error al eliminar alumno"}, status=status.HTTP_400_BAD_REQUEST)