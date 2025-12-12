from rest_framework import generics,viewsets
from .models import Ledger, Sale, Purchase, Investment, Expense
from .serializers import LedgerSerializer, SaleSerializer, PurchaseSerializer
from rest_framework.permissions import IsAuthenticated 
from rest_framework.views import APIView
from .permissions import HasLedgerPermission
from .services import check_stock, ledger_new_total_and_type, LedgerService
from django.core.exceptions import ValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError
from .services import StockService
from rest_framework.response import Response
from django.utils import timezone

class LedgerListCreateView(generics.ListCreateAPIView):
    queryset = Ledger.objects.all()
    serializer_class = LedgerSerializer
    permission_classes = [IsAuthenticated, HasLedgerPermission]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)



class LedgerViewSet(viewsets.ModelViewSet):
    queryset = Ledger.objects.filter(is_deleted=False).order_by('-id')
    serializer_class = LedgerSerializer
    permission_classes = [IsAuthenticated, HasLedgerPermission]
    required_groups = ['ledger_manager']

    def perform_create(self, serializer):
        data = serializer.validated_data.copy()
        ledger_type = data["ledger_type"]

        try:
            if ledger_type in ["sale", "purchase"]:
                if "quantity" not in data:
                    raise ValidationError("quantity is required for sale/purchase")

                stock_check_data = {
                    "category_id": data["category"].id,
                    "quantity": data["quantity"],
                    "ledger_type": ledger_type,
                }

                last_quantity = check_stock(stock_check_data)
            else:
                last_quantity = None

            # Step 2: Calculate new total & type
            last_ledger = Ledger.objects.order_by("-id").first()
            last_id = last_ledger.id if last_ledger else None

            result = ledger_new_total_and_type(
                {"ledger_type": ledger_type, "amount": data["amount"]}
            )
            data['user_id'] = self.request.data.get("user_id")
            
            new_investment = LedgerService.investment_new_total(data)
            # Step 3: Save with computed fields
            ledger = serializer.save()

            ledger.total_amount = result["new_total"]
            ledger.type = result["type"]
            ledger.save(update_fields=["total_amount", "type"])
            data['ledger_id'] = ledger.id
            match ledger_type:
                case "sale":
                    # Step 1: Create sale
                    allowed_fields = ["ledger_id", "quantity", "rate", "amount"]
                    sale_data = {k: v for k, v in data.items() if k in allowed_fields}

                    Sale.objects.create(**sale_data)

                    # Step 2: Update stock
                    StockService().update_stock(data, last_quantity)
                
                # add other cases if needed
                case "purchase":
                    # ...
                    allowed_fields = ["ledger_id"]
                    purchase_data = {k: v for k, v in data.items() if k in allowed_fields}

                    # Step 2: Create purchase entry
                    Purchase.objects.create(**purchase_data)
                    StockService().update_stock(data, last_quantity)
                    pass

                case "expense":
                    # ... expense
                    allowed_fields = ["ledger_id", "amount"]
                    expense_data = {k: v for k, v in data.items() if k in allowed_fields}
                    Expense.objects.create(**expense_data)
                    pass

                case "investment":
                    # Step 1: Create sale
                    investment_data = {
                        "ledger_id": ledger.id,
                        "user_id": data["user_id"],
                        "type": data.get("ledger_type", "investment"),
                        "amount": data["amount"],
                        "total_amount": new_investment,
                        "date": data["date"],
                    }

                    Investment.objects.create(**investment_data)
                
                case "withdraw":
                    # Step 1: Create sale
                    investment_data = {
                        "ledger_id": ledger.id,
                        "user_id": data["user_id"],
                        "type": data.get("ledger_type", "withdraw"),
                        "amount": data["amount"],
                        "total_amount": new_investment,
                        "date": data["date"],
                    }

                    Investment.objects.create(**investment_data)

        except ValidationError as e:  # Django validation
            raise DRFValidationError({"stock": str(e)})
    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.deleted_at = timezone.now()
        instance.save(update_fields=["is_deleted", "deleted_at"])


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer
    required_groups = ['ledger_manager']


class PurchaseViewSet(viewsets.ModelViewSet):
    queryset = Purchase.objects.all()
    serializer_class = PurchaseSerializer
    required_groups = ['ledger_manager']

class BillNumber(APIView):
    def get(self, request):
        last_ledger = Ledger.objects.order_by('-id').first()
        last_id = last_ledger.id if last_ledger else 0
        bill_number = last_id + 1
        return Response({"bill_number": bill_number})
