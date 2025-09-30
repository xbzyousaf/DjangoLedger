from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LedgerViewSet
from .views import LedgerListCreateView, LedgerDetailView


router = DefaultRouter()
router.register(r'ledgers', LedgerViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path("ledgers/", LedgerListCreateView.as_view(), name="ledger-list-create"),
    path("ledgers/<int:pk>/", LedgerDetailView.as_view(), name="ledger-detail"),
]
