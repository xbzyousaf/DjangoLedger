from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LedgerViewSet
from .views import LedgerListCreateView,  BillNumber


router = DefaultRouter()
router.register(r'ledgers', LedgerViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path("bill-number/", BillNumber.as_view(), name="bill-number"),
]
