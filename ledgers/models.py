from django.db import models
from customers.models import Customer
from django.contrib.auth.models import User
from category.models import Category
from decimal import Decimal
from django.core.exceptions import ValidationError
from .enums import AppEnum

class Ledger(models.Model):
    CREDIT = 'credit'
    DEBIT = 'debit'
    TYPE_CHOICES = [
        (CREDIT, 'Credit'),
        (DEBIT, 'Debit'),
    ]

    SALE = 'sale'
    PURCHASE = 'purchase'
    EXPENSE = 'expense'
    INVESTMENT = 'investment'
    WITHDRAW = 'withdraw'
    REPAYMENT = 'repayment'
    OTHER = 'other'
    LEDGER_TYPE_CHOICES = [
        (SALE, 'Sale'),
        (PURCHASE, 'Purchase'),
        (EXPENSE, 'Expense'),
        (INVESTMENT, 'Investment'),
        (WITHDRAW, 'Withdraw'),
        (REPAYMENT, 'Repayment'),
        (OTHER, 'Other'),
    ]

    PAYMENT_TYPE_CHOICES = [
        ('cash', 'Cash'),
        ('loan', 'Loan'),
        ('mix', 'Mix'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('bank', 'Bank'),
    ]

    description = models.CharField(max_length=255)
    bill_no = models.CharField(max_length=255, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(max_length=6, choices=TYPE_CHOICES)
    date = models.DateField()

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ledgers')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='ledgers')


    ledger_type = models.CharField(max_length=20, choices=LEDGER_TYPE_CHOICES)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    payment_type = models.CharField(max_length=10, choices=PAYMENT_TYPE_CHOICES, null=True, blank=True)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD_CHOICES, null=True, blank=True)

    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    remaining_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    quantity = models.CharField(max_length=255, null=True, blank=True)
    rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='ledgers',null=True,blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.description} - {self.type} ({self.amount})"
    


class Sale(models.Model):
    ledger = models.OneToOneField(Ledger, on_delete=models.CASCADE, related_name="sale")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"),null=True,blank=True)
    rate = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    amount = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal("0.00"))

    def __str__(self):
        return f"Sale #{self.id} (Ledger {self.ledger.id})"


class Purchase(models.Model):
    ledger = models.OneToOneField(Ledger, on_delete=models.CASCADE, related_name="purchase")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Purchase #{self.id} (Ledger {self.ledger.id})"

class Stock(models.Model):
    category_id = models.IntegerField()
    total_quantity = models.IntegerField()

    @staticmethod
    def check_stock(data):
        last_stock = Stock.objects.filter(category_id=data['category_id']).first()
        last_quantity = last_stock.total_quantity if last_stock else 0

        if data['ledger_type'] == AppEnum.SALE.value:
            if last_quantity < data['quantity']:
                raise ValidationError(f"Not enough stock available. Only {last_quantity} left.")

        return last_quantity


class Investment(models.Model):
    TYPE_CHOICES = [
        ("investment", "Investment"),
        ("withdraw", "Withdraw"),
    ]

    user = models.ForeignKey(
        "auth.User",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="investments",
    )
    ledger = models.ForeignKey(
        "Ledger",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="investments",
    )
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    amount = models.IntegerField()
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    date = models.DateField(auto_now_add=True)  # similar to default(now()) in Laravel
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.type.capitalize()} - {self.amount} ({self.date})"
    

class Expense(models.Model):
    ledger = models.ForeignKey(
        'Ledger', 
        on_delete=models.CASCADE, 
        related_name='expenses'
    )
    amount = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        null=True, 
        blank=True
    )
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f"Expense #{self.id} - {self.amount}"

class AccountReceivable(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='account_receivables',
        null=True,        # Optional if some records may not have a customer
        blank=True
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='account_receivables',
        null=True,        # Optional if category may be missing
        blank=True
    )
    balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal("0.00")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "account_receivables"
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "category"],
                name="unique_customer_category_receivable"
            )
        ]

    def __str__(self):
        return f"{self.customer} - {self.category} ({self.balance})"


class AccountPayable(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='account_payables',
        null=True,
        blank=True
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='account_payables',
        null=True,
        blank=True
    )
    balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal("0.00")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "account_payables"
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "category"],
                name="unique_customer_category_payable"
            )
        ]

    def __str__(self):
        return f"{self.customer} - {self.category} ({self.balance})"