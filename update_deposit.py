import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

from accounts.models import Transaction, Wallet
from django.contrib.auth.models import User
from dashboard.models import Notification

def update_completed_deposits():
    # Get all completed deposits
    completed_deposits = Transaction.objects.filter(
        transaction_type='DEPOSIT',
        status='COMPLETED'
    )
    
    print(f"Found {completed_deposits.count()} completed deposits")
    
    for deposit in completed_deposits:
        try:
            # Update user wallet balance
            wallet = deposit.user.wallet
            wallet.balance += deposit.amount
            wallet.save()
            
            # Update user profile balance
            profile = deposit.user.profile
            profile.balance += deposit.amount
            profile.save()
            
            # Create notification for user
            Notification.objects.create(
                user=deposit.user,
                notification_type='DEPOSIT',
                title='Deposit Credited',
                message=f'Your deposit of ${float(deposit.amount):.2f} has been credited to your balance.'
            )
            
            print(f"Updated balance for user {deposit.user.username}, deposit amount: ${float(deposit.amount):.2f}")
        except Exception as e:
            print(f"Error updating deposit {deposit.id} for user {deposit.user.username}: {str(e)}")

if __name__ == "__main__":
    update_completed_deposits()
    print("Done!") 