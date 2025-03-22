from rest_framework import serializers
from .models import InvestmentPlan, Investment, Profit, WithdrawalRequest

class InvestmentPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvestmentPlan
        fields = [
            'id', 'name', 'description', 'minimum_amount', 
            'maximum_amount', 'roi_percentage', 'duration', 
            'duration_days', 'is_active', 'created_at'
        ]

class InvestmentSerializer(serializers.ModelSerializer):
    plan_name = serializers.ReadOnlyField(source='plan.name')
    plan_roi = serializers.ReadOnlyField(source='plan.roi_percentage')
    username = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = Investment
        fields = [
            'id', 'investment_id', 'user', 'username', 'plan', 
            'plan_name', 'plan_roi', 'amount', 'status', 
            'start_date', 'end_date', 'created_at'
        ]

class ProfitSerializer(serializers.ModelSerializer):
    investment_id = serializers.ReadOnlyField(source='investment.investment_id')
    plan_name = serializers.ReadOnlyField(source='investment.plan.name')
    username = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = Profit
        fields = [
            'id', 'investment', 'investment_id', 'user', 
            'username', 'plan_name', 'amount', 'status', 
            'profit_date', 'created_at'
        ]

class WithdrawalRequestSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = WithdrawalRequest
        fields = [
            'id', 'request_id', 'user', 'username', 'amount', 
            'wallet_address', 'status', 'transaction_hash', 
            'notes', 'created_at', 'updated_at'
        ] 