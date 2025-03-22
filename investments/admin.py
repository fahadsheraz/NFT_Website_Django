from django.contrib import admin
from .models import InvestmentPlan, Investment, Profit, WithdrawalRequest

@admin.register(InvestmentPlan)
class InvestmentPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'minimum_amount', 'maximum_amount', 'roi_percentage', 'duration', 'duration_days', 'is_active')
    search_fields = ('name',)
    list_filter = ('duration', 'is_active', 'created_at')

@admin.register(Investment)
class InvestmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_investment_type', 'amount', 'profit_rate', 'status', 'start_date', 'end_date', 'created_at')
    search_fields = ('user__username', 'user__email', 'investment_id')
    list_filter = ('status', 'created_at')
    readonly_fields = ('investment_id',)
    
    def get_investment_type(self, obj):
        if obj.plan:
            return f"Plan: {obj.plan.name}"
        elif obj.nft:
            return f"NFT: {obj.nft.name}"
        return "Unknown"
    get_investment_type.short_description = "Investment Type"

@admin.register(Profit)
class ProfitAdmin(admin.ModelAdmin):
    list_display = ('user', 'investment', 'amount', 'status', 'date', 'created_at')
    search_fields = ('user__username', 'user__email')
    list_filter = ('status', 'date', 'created_at')

@admin.register(WithdrawalRequest)
class WithdrawalRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'status', 'created_at')
    search_fields = ('user__username', 'user__email', 'request_id', 'wallet_address')
    list_filter = ('status', 'created_at')
    readonly_fields = ('request_id',)
    
    def get_actions(self, request):
        actions = super().get_actions(request)
        if 'delete_selected' in actions:
            del actions['delete_selected']
        return actions
    
    def has_delete_permission(self, request, obj=None):
        return False
