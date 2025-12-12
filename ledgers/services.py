from django.core.exceptions import ValidationError
from .models import Stock, Ledger, Investment
from .enums import AppEnum
from decimal import Decimal, InvalidOperation

# --------------------------
# Stock check service
# --------------------------
def check_stock(data):
    """
    Validate if there is enough stock before processing a sale.
    """
    last_stock = Stock.objects.filter(category_id=data["category_id"]).first()
    last_quantity = last_stock.total_quantity if last_stock else 0

    if data["ledger_type"] == AppEnum.SALE.value:
        if last_quantity < int(data["quantity"]):
            raise ValidationError(
                f"Not enough stock available. Only {last_quantity} left."
            )

    return last_quantity


# --------------------------
# Ledger total service
# --------------------------
LOW_BALANCE_ERROR = "Insufficient balance for this transaction."


def ledger_new_total_and_type(request_data, ledger_id=None):
    # Step 1: Get latest or previous ledger
    query = Ledger.objects.all()
    if ledger_id:
        query = query.filter(id__lt=ledger_id)  # previous before this id

    latest_ledger = query.order_by("-id").first()

    previous_total = (
        Decimal(str(latest_ledger.total_amount))
        if latest_ledger and latest_ledger.total_amount is not None
        else Decimal("0")
    )

    # Step 2: Get type (Credit/Debit)
    type_value = get_ledger_type(request_data.get("ledger_type"))

    # Step 3: Calculate new total
    try:
        amount = Decimal(str(request_data.get("amount", 0)))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError({"amount": "Invalid numeric value."})

    if type_value == AppEnum.CREDIT.value:
        new_total = previous_total + amount
    else:  # Debit
        new_total = previous_total - amount

    # Step 4: Validate balance
    if new_total < 0:
        raise ValidationError({"amount": [LOW_BALANCE_ERROR]})

    return {"new_total": new_total, "type": type_value}
# --------------------------
# Ledger type helper
# --------------------------
def get_ledger_type(ledger_type: str) -> str:
    """
    Map ledger_type string to AppEnum value.
    Equivalent to PHP's match statement.
    """
    ledger_type = ledger_type.lower()

    debit_types = ["purchase", "expense", "withdraw", "repayment", "other"]
    credit_types = ["sale", "investment"]

    if ledger_type in debit_types:
        return AppEnum.DEBIT.value
    elif ledger_type in credit_types:
        return AppEnum.CREDIT.value

    # Default: raise validation error if no match
    raise ValidationError({
        "ledger_type": ["Invalid ledger type."]
    })


class LedgerRepository:
    @staticmethod
    def create(attributes: dict):
        """
        Equivalent to Laravel's Model::create().
        """
        instance = Ledger(**attributes)   # newModelInstance
        instance.save()                   # save to DB
        return instance                   # return saved instance
    

class StockService:
    @staticmethod
    def update_stock(data: dict, last_quantity: Decimal):
        """
        Update or create stock record based on ledger type (sale/purchase/etc.)
        """

        try:
            quantity = Decimal(str(data.get("quantity", 0)))
        except Exception:
            raise ValidationError({"quantity": "Invalid numeric value."})

        ledger_type = data.get("ledger_type")

        # Determine new quantity based on ledger type
        if ledger_type == AppEnum.SALE.value:
            new_quantity = last_quantity - quantity
        else:
            new_quantity = last_quantity + quantity

        # Prevent negative stock (optional, but good practice)
        if new_quantity < 0:
            raise ValidationError({"quantity": "Stock cannot go below zero."})

        # Update or create the stock record
        stock, created = Stock.objects.update_or_create(
            category_id=data.get("category").id,
            defaults={"total_quantity": new_quantity}
        )

        return stock
    

class LedgerService:
    LOW_BALANCE_ERROR = "Insufficient balance."

    @staticmethod
    def investment_new_total(data: dict, investment_id: int = None):
        """
        Calculate updated investment total for a user.
        """
        query = Investment.objects.filter(user_id=data["user_id"])

        # exclude current record when updating
        if investment_id:
            query = query.filter(id__lt=investment_id)

        latest_investment = query.order_by("-id").first()
        previous_investment = float(latest_investment.total_amount if latest_investment else 0)

        amount = float(data["amount"])  # ensure numeric
        ledger_type = data["ledger_type"]

        if ledger_type == "investment":
            new_investment = previous_investment + amount
        elif ledger_type == "withdraw":
            new_investment = previous_investment - amount
        else:
            new_investment = previous_investment

        if new_investment < 0:
            raise ValidationError({"amount": [LedgerService.LOW_BALANCE_ERROR]})

        return new_investment