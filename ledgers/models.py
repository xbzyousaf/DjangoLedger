from django.db import models
from customers.models import Customer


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

    ledger_type = models.CharField(max_length=20, choices=LEDGER_TYPE_CHOICES)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    payment_type = models.CharField(max_length=10, choices=PAYMENT_TYPE_CHOICES, null=True, blank=True)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD_CHOICES, null=True, blank=True)

    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    remaining_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    quantity = models.CharField(max_length=255, null=True, blank=True)
    rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='ledgers')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.description} - {self.type} ({self.amount})"
    


class Sale(models.Model):
    ledger = models.OneToOneField(Ledger, on_delete=models.CASCADE, related_name="sale")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Sale #{self.id} (Ledger {self.ledger.id})"


class Purchase(models.Model):
    ledger = models.OneToOneField(Ledger, on_delete=models.CASCADE, related_name="purchase")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Purchase #{self.id} (Ledger {self.ledger.id})"
