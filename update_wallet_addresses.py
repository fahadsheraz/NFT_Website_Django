import os
import django
import uuid

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import Wallet

def generate_ethereum_address():
    """Generate a random Ethereum-style wallet address"""
    return f"0x{uuid.uuid4().hex[:40]}"

def update_wallet_addresses():
    """Update all wallet addresses for users"""
    users = User.objects.all()
    updated_count = 0
    
    for user in users:
        try:
            # Get or create wallet
            wallet, created = Wallet.objects.get_or_create(user=user)
            
            # Check if wallet has an address
            if not wallet.address or wallet.address == "":
                wallet.address = generate_ethereum_address()
                wallet.save()
                updated_count += 1
                print(f"Updated wallet address for user: {user.username}")
        except Exception as e:
            print(f"Error updating wallet for {user.username}: {str(e)}")
    
    print(f"Updated {updated_count} wallet addresses out of {users.count()} users")

if __name__ == "__main__":
    print("Starting wallet address update...")
    update_wallet_addresses()
    print("Wallet address update completed!") 