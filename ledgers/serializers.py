from rest_framework import serializers
from .models import Ledger, Sale, Purchase
from django.contrib.auth.models import User

class LedgerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ledger
        fields = '__all__'
        read_only_fields = ['id', 'created_by', 'total_amount', 'type', 'created_at', 'updated_at']


class SaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
        fields = '__all__'


class PurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Purchase
        fields = '__all__'
