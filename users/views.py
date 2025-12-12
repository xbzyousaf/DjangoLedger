from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.contrib.auth.models import User, Group
from .serializers import RegisterSerializer, UserSerializer
from rest_framework.serializers import ModelSerializer
from django.contrib.auth.models import Group, Permission
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.apps import apps
from rest_framework.permissions import IsAuthenticated



class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # create or get token for this user
        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "user": UserSerializer(user).data,
            "token": token.key,
        }, status=status.HTTP_201_CREATED)


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
def setup_groups(request):
    """
    Public endpoint to create default groups.
    """
    groups = ["Authors", "Readers", "Editors", "Admins"]
    created = []

    for g in groups:
        group, was_created = Group.objects.get_or_create(name=g)
        if was_created:
            created.append(g)

    return Response({"created_groups": created or "No new groups created"})


class UserListView(generics.ListAPIView):
    """
    Public endpoint: list all users (⚠️ careful in production).
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]  # ✅ no auth required


class AssignGroupView(APIView):
    """
    Public endpoint to assign a user to a group (⚠️ dangerous if left open).
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get("username")
        group_name = request.data.get("group")

        if not username or not group_name:
            return Response(
                {"error": "Both 'username' and 'group' are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        group, _ = Group.objects.get_or_create(name=group_name)
        user.groups.add(group)

        return Response({
            "message": f"User '{user.username}' added to group '{group.name}'",
            "user": UserSerializer(user).data,
            "groups": list(user.groups.values_list("name", flat=True))
        })


class GroupPermissionsView(APIView):
    """
    Public endpoint to view group permissions.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, *args, **kwargs):
        group_name = request.query_params.get("group")

        if not group_name:
            return Response(
                {"error": "Query parameter 'group' is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            group = Group.objects.get(name=group_name)
        except Group.DoesNotExist:
            return Response({"error": "Group not found"}, status=status.HTTP_404_NOT_FOUND)

        permissions_list = group.permissions.values(
            "id", "codename", "name", "content_type__model"
        )

        return Response({
            "group": group.name,
            "permissions": list(permissions_list)
        })

class GroupSerializer(ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name"]

class GroupListCreateView(generics.ListCreateAPIView):
    """
    GET /api/groups/  -> list all groups
    POST /api/groups/ -> create a new group
    """
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.AllowAny]  # 🔓 open (restrict if needed)

    def create(self, request, *args, **kwargs):
        group_name = request.data.get("name")
        if not group_name:
            return Response(
                {"error": "Group name is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        group, created = Group.objects.get_or_create(name=group_name)
        if created:
            return Response(
                {"message": f"Group '{group.name}' created successfully"},
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {"message": f"Group '{group.name}' already exists"},
                status=status.HTTP_200_OK
            )
        


class AssignPermissionToGroupView(APIView):
    """
    POST /api/groups/assign-permission/
    {
        "group": "Managers",
        "permissions": ["add_user", "change_user"]
    }
    """
    permission_classes = [permissions.AllowAny]  # 🔓 open for now; restrict later

    def post(self, request, *args, **kwargs):
        group_name = request.data.get("group")
        permissions_list = request.data.get("permissions", [])

        if not group_name or not isinstance(permissions_list, list):
            return Response(
                {"error": "Group and permissions list are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            group = Group.objects.get(name=group_name)
        except Group.DoesNotExist:
            return Response(
                {"error": f"Group '{group_name}' not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        assigned = []
        not_found = []

        for codename in permissions_list:
            try:
                perm = Permission.objects.get(codename=codename)
                group.permissions.add(perm)
                assigned.append(codename)
            except Permission.DoesNotExist:
                not_found.append(codename)

        return Response({
            "group": group.name,
            "assigned": assigned,
            "not_found": not_found,
            "all_permissions": list(group.permissions.values_list("codename", flat=True))
        }, status=status.HTTP_200_OK)
    

class CreateCustomPermissionView(APIView):
    """
    POST /api/permissions/create/
    {
        "model": "ledger",
        "app_label": "ledgers",
        "codename": "can_review_ledger",
        "name": "Can review ledger"
    }
    """
    permission_classes = [permissions.AllowAny]  # 🔓 open for now

    def post(self, request, *args, **kwargs):
        model = request.data.get("model")
        app_label = request.data.get("app_label")
        codename = request.data.get("codename")
        name = request.data.get("name")

        if not all([model, app_label, codename, name]):
            return Response(
                {"error": "model, app_label, codename, and name are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            model_class = apps.get_model(app_label, model)
        except LookupError:
            return Response(
                {"error": f"Model '{model}' not found in app '{app_label}'"},
                status=status.HTTP_404_NOT_FOUND,
            )

        content_type = ContentType.objects.get_for_model(model_class)
        permission, created = Permission.objects.get_or_create(
            codename=codename,
            name=name,
            content_type=content_type,
        )

        return Response(
            {
                "id": permission.id,
                "codename": permission.codename,
                "name": permission.name,
                "created": created,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )