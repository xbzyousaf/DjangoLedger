from rest_framework import generics,viewsets
from .models import Ledger, Sale, Purchase
from .serializers import LedgerSerializer, SaleSerializer, PurchaseSerializer
from .permissions import HasGroupPermission
from rest_framework.permissions import IsAuthenticated 

class LedgerListCreateView(generics.ListCreateAPIView):
    queryset = Ledger.objects.all()
    serializer_class = LedgerSerializer
    permission_classes = [IsAuthenticated, HasGroupPermission]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)



class LedgerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Ledger.objects.all()
    serializer_class = LedgerSerializer


class LedgerViewSet(viewsets.ModelViewSet):
    queryset = Ledger.objects.all()
    serializer_class = LedgerSerializer
    required_groups = ['ledger_manager']


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer
    required_groups = ['ledger_manager']


class PurchaseViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer
    required_groups = ['ledger_manager']

