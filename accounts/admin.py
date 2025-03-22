from django.contrib import admin
from .models import UserProfile, Wallet, Transaction, ReferralBonus
from django.contrib import messages
from dashboard.models import Notification

def approve_deposit(modeladmin, request, queryset):
    """Admin action to approve deposits and update user wallet balance"""
    for transaction in queryset:
        if transaction.transaction_type == 'DEPOSIT' and transaction.status == 'PENDING':
            # Update transaction status
            transaction.status = 'COMPLETED'
            transaction.save()
            
            # Update user wallet balance
            wallet = transaction.user.wallet
            wallet.balance += transaction.amount
            wallet.save()
            
            # Update user profile balance
            profile = transaction.user.profile
            profile.balance += transaction.amount
            profile.save()
            
            # Create notification for user
            Notification.objects.create(
                user=transaction.user,
                notification_type='DEPOSIT',
                title='Deposit Approved',
                message=f'Your deposit of ${float(transaction.amount):.2f} has been approved and added to your balance.'
            )
            
            messages.success(request, f"Deposit of ${float(transaction.amount):.2f} for {transaction.user.username} approved successfully.")
        else:
            messages.error(request, f"Transaction {transaction.id} is not a pending deposit.")

approve_deposit.short_description = "Approve selected deposits and update balances"

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'referral_code', 'balance', 'created_at')
    search_fields = ('user__username', 'user__email', 'referral_code')
    list_filter = ('created_at',)
    readonly_fields = ('referral_code',)

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance', 'created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    list_filter = ('created_at',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'amount', 'status', 'created_at')
    search_fields = ('user__username', 'user__email', 'transaction_id')
    list_filter = ('transaction_type', 'status', 'created_at')
    readonly_fields = ('transaction_id',)
    actions = [approve_deposit]

@admin.register(ReferralBonus)
class ReferralBonusAdmin(admin.ModelAdmin):
    list_display = ('user', 'referred_user', 'level', 'amount', 'created_at')
    search_fields = ('user__username', 'referred_user__username')
    list_filter = ('level', 'created_at')
