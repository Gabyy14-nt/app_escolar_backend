import json
from django.db import transaction
from django.contrib.auth.models import Group, User
from rest_framework import permissions, generics, status
from rest_framework.response import Response
from app_escolar_backend.serializers import UserSerializer, MaestroSerializer
from app_escolar_backend.models import Maestros


class MaestrosAll(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    #Obtener todos los maestros
    # Necesita permisos de autenticación de usuario para poder acceder a la petición
    def get(self, request, *args, **kwargs):
        maestros = Maestros.objects.filter(user__is_active=True).order_by("id")
        lista = MaestroSerializer(maestros, many=True).data
        return Response(lista, 200)


class MaestrosView(generics.CreateAPIView):
    # Permisos por método (sobreescribe el comportamiento default)
    # Verifica que el usuario esté autenticado para las peticiones GET, PUT y DELETE
    def get_permissions(self):
        if self.request.method in ['GET', 'PUT', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [] # POST no requiere autenticación

    # Obtener un maestro específico por su ID (GET /maestros/?id=)
    def get(self, request, *args, **kwargs):
        maestro_id = request.GET.get("id") or request.query_params.get("id")
        maestro = Maestros.objects.filter(id=maestro_id, user__is_active=True).first()
        if not maestro:
            return Response({"message": "Maestro no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        data = MaestroSerializer(maestro).data
        # materias_array se guarda como texto JSON; aquí se regresa como lista
        if isinstance(data, dict) and "materias_array" in data:
            try:
                data["materias_array"] = json.loads(data["materias_array"])
            except Exception:
                data["materias_array"] = []
        return Response(data, status=status.HTTP_200_OK)

    # Registrar nuevo maestro
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        
        # Serializamos los datos de autenticación del maestro para validarlos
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

            # Se guarda el rol -> maestro
            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)

            # El arreglo de materias se convierte a texto JSON para guardarlo en un TextField
            materias = request.data.get('materias_array', [])
            if isinstance(materias, list):
                materias = json.dumps(materias, ensure_ascii=False)

            # Almacenar los datos adicionales del maestro
            maestro = Maestros.objects.create(
                user=user,
                id_trabajador=request.data['id_trabajador'],
                fecha_nacimiento=request.data['fecha_nacimiento'],
                telefono=request.data['telefono'],
                rfc=request.data['rfc'].upper(),
                cubiculo=request.data['cubiculo'],
                edad=request.data['edad'],
                area_investigacion=request.data['area_investigacion'],
                materias_array=materias
            )
            maestro.save()

            return Response({"Maestro creado correctamente": maestro.id}, 201)
        return Response(user.errors, status=status.HTTP_400_BAD_REQUEST)

    # Actualizar datos de un maestro específico por su ID (el email y la contraseña no se modifican)
    @transaction.atomic
    def put(self, request, *args, **kwargs):
        maestro_id = request.data.get("id") or request.GET.get("id")
        maestro = Maestros.objects.filter(id=maestro_id, user__is_active=True).first()
        if not maestro:
            return Response({"message": "Maestro no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        user = maestro.user
        user.first_name = request.data.get("first_name", user.first_name)
        user.last_name = request.data.get("last_name", user.last_name)
        user.save()

        maestro.id_trabajador = request.data.get("id_trabajador", maestro.id_trabajador)
        # La fecha puede llegar como "2000-01-31" o como ISO ("2000-01-31T06:00:00.000Z"):
        # el campo es DateField, así que nos quedamos solo con "AAAA-MM-DD"
        if request.data.get("fecha_nacimiento"):
            maestro.fecha_nacimiento = str(request.data["fecha_nacimiento"])[:10]
        maestro.telefono = request.data.get("telefono", maestro.telefono)
        if request.data.get("rfc"):
            maestro.rfc = request.data["rfc"].upper()
        maestro.cubiculo = request.data.get("cubiculo", maestro.cubiculo)
        maestro.edad = request.data.get("edad", maestro.edad)
        maestro.area_investigacion = request.data.get("area_investigacion", maestro.area_investigacion)

        # Materias: pueden llegar como "materias" o como "materias_array" (lista o texto JSON)
        materias_entrada = request.data.get("materias", request.data.get("materias_array"))
        if materias_entrada is not None:
            if isinstance(materias_entrada, str):
                maestro.materias_array = materias_entrada
            else:
                maestro.materias_array = json.dumps(materias_entrada, ensure_ascii=False)

        maestro.save()
        return Response({"message": "Maestro actualizado correctamente"}, status=status.HTTP_200_OK)

    # Eliminar un maestro específico por su ID (petición DELETE)
    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        maestro_id = request.GET.get("id") or request.data.get("id")
        maestro = Maestros.objects.filter(id=maestro_id).first()
        if not maestro:
            return Response({"message": "Maestro no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        try:
            # Al borrar el User se elimina en cascada su perfil de maestro
            maestro.user.delete()
            return Response({"details": "Maestro eliminado"}, status=status.HTTP_200_OK)
        except Exception:
            return Response({"details": "Error al eliminar maestro"}, status=status.HTTP_400_BAD_REQUEST)