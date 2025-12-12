from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import RegisterView, CreateCustomPermissionView,AssignPermissionToGroupView,GroupListCreateView, setup_groups, UserListView , AssignGroupView,GroupPermissionsView, UserDetailView

router = DefaultRouter()

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', RegisterView.as_view(), name="register"),
    path('auth/login/', obtain_auth_token, name='api_token_auth'),
    path('users/', UserListView.as_view(), name='user-list'),
    path('setup-groups/', setup_groups, name="setup_groups"),
    path("groups/", GroupListCreateView.as_view(), name="create-group"),
    path("assign-group/", AssignGroupView.as_view(), name="assign-group"),
    path("groups/assign-permission/", AssignPermissionToGroupView.as_view(), name="assign-permission"),
    path("group-permissions/", GroupPermissionsView.as_view(), name="group-permissions"),
    path("permissions/create", CreateCustomPermissionView.as_view(), name="group-permissions"),
    path("user/detail/", UserDetailView.as_view(), name="user-detail"),

]
