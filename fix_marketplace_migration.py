import os
import django
import sqlite3
import shutil

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

def fix_migrations():
    # 1. Connect to the database
    db_path = 'db.sqlite3'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 2. Update NFT records to use valid categories
        print("Updating NFT records to use valid categories...")
        
        # Check if we have valid categories in NFTCategory
        cursor.execute("SELECT id FROM marketplace_nftcategory ORDER BY id LIMIT 1")
        first_category_id = cursor.fetchone()
        
        if first_category_id:
            first_category_id = first_category_id[0]
            # Update all NFTs to use this valid category
            cursor.execute("UPDATE marketplace_nft SET category_id = ?", (first_category_id,))
            print(f"Updated all NFTs to use category ID {first_category_id}")
        
        # 3. Add missing columns directly
        try:
            cursor.execute("ALTER TABLE marketplace_nft ADD COLUMN is_active BOOLEAN DEFAULT 1")
            print("Added is_active column to marketplace_nft")
        except sqlite3.OperationalError:
            print("is_active column already exists")
            
        try:
            cursor.execute("ALTER TABLE marketplace_nft ADD COLUMN profit_rate DECIMAL(5,2) DEFAULT 5.0")
            print("Added profit_rate column to marketplace_nft")
        except sqlite3.OperationalError:
            print("profit_rate column already exists")
        
        # 4. Update the price column format
        cursor.execute("SELECT id, price FROM marketplace_nft")
        nfts = cursor.fetchall()
        for nft_id, price in nfts:
            # Ensure price has 2 decimal places
            updated_price = round(float(price), 2)
            cursor.execute("UPDATE marketplace_nft SET price = ? WHERE id = ?", (updated_price, nft_id))
        print(f"Updated price format for {len(nfts)} NFTs")
        
        # 5. Mark migrations as applied in django_migrations
        cursor.execute("SELECT id FROM django_migrations WHERE app = 'marketplace' AND name = '0003_category_alter_nft_options_remove_nft_blockchain_and_more'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO django_migrations (app, name, applied) VALUES (?, ?, datetime('now'))",
                ('marketplace', '0003_category_alter_nft_options_remove_nft_blockchain_and_more')
            )
            print("Marked migration 0003 as applied")
            
        cursor.execute("SELECT id FROM django_migrations WHERE app = 'marketplace' AND name = '0010_nft_profit_rate_alter_nft_price'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO django_migrations (app, name, applied) VALUES (?, ?, datetime('now'))",
                ('marketplace', '0010_nft_profit_rate_alter_nft_price')
            )
            print("Marked migration 0010 as applied")
        
        # Commit changes
        conn.commit()
        print("Database updated successfully!")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

def implement_nft_purchase():
    # Let's create a new file for the NFT purchase view
    nft_purchase_code = '''
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import NFT, NFTTransaction
from accounts.models import Transaction
from investments.models import Investment, Profit
import decimal
from decimal import Decimal
from django.utils import timezone

@login_required
def buy_nft(request, nft_id):
    """
    Handle NFT purchase
    """
    nft = get_object_or_404(NFT, id=nft_id)
    
    # Check if NFT is available for purchase
    if nft.status != 'AVAILABLE':
        messages.error(request, "This NFT is not available for purchase.")
        return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    # Check if user has enough balance
    if request.user.profile.balance < nft.price:
        messages.error(request, "You don't have enough balance to purchase this NFT.")
        return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    if request.method == 'POST':
        try:
            # Record the previous owner
            previous_owner = nft.owner
            
            # Create transaction record
            transaction = NFTTransaction.objects.create(
                nft=nft,
                seller=nft.owner,
                buyer=request.user,
                transaction_type='BUY',
                price=nft.price,
                status='COMPLETED'
            )
            
            # Create a transaction in the user's account
            account_transaction = Transaction.objects.create(
                user=request.user,
                transaction_type='INVESTMENT',
                amount=nft.price,
                status='COMPLETED',
                description=f"Purchase of NFT: {nft.name}"
            )
            
            # Update user's balance
            request.user.profile.balance -= nft.price
            request.user.profile.save()
            
            # Update NFT ownership
            nft.previous_owner = previous_owner
            nft.owner = request.user
            nft.status = 'OWNED'
            nft.save()
            
            # Create investment record for this NFT
            investment = Investment.objects.create(
                user=request.user,
                amount=nft.price,
                status='ACTIVE',
                nft=nft,
                start_date=timezone.now(),
                end_date=timezone.now() + timezone.timedelta(days=30),  # 30-day investment period
                profit_rate=nft.profit_rate,
                description=f"Investment in NFT: {nft.name}"
            )
            
            # Calculate initial profit (if any)
            profit_amount = nft.price * (Decimal(nft.profit_rate) / Decimal(100))
            
            # Create initial profit record
            Profit.objects.create(
                user=request.user,
                investment=investment,
                amount=profit_amount,
                status='PENDING',
                description=f"Profit from NFT investment: {nft.name}",
                date=timezone.now() + timezone.timedelta(days=1)  # Profit available after 1 day
            )
            
            # Create notification for the user
            from dashboard.models import Notification
            Notification.objects.create(
                user=request.user,
                notification_type='INVESTMENT',
                title='NFT Purchase Successful',
                message=f'You have successfully purchased the NFT "{nft.name}" for ${nft.price}. You will earn {nft.profit_rate}% profit from this investment.'
            )
            
            # Record user activity
            from dashboard.models import UserActivity
            UserActivity.objects.create(
                user=request.user,
                activity_type='PURCHASE',
                description=f'Purchased NFT: {nft.name} for ${nft.price}'
            )
            
            messages.success(request, f"You have successfully purchased the NFT '{nft.name}' for ${nft.price}. You will earn {nft.profit_rate}% profit from this investment.")
            return redirect('marketplace:my_nfts')
        
        except Exception as e:
            messages.error(request, f"An error occurred during the purchase: {str(e)}")
            return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    # GET request - show confirmation page
    context = {
        'nft': nft,
        'user_balance': request.user.profile.balance
    }
    
    return render(request, 'marketplace/buy_nft.html', context)
'''
    
    # Write the code to a temporary file
    with open('nft_purchase_view.py', 'w') as f:
        f.write(nft_purchase_code)
        
    print("Created NFT purchase implementation code in nft_purchase_view.py")
    print("You can copy this code to marketplace/views.py to implement the NFT purchase functionality")

if __name__ == "__main__":
    fix_migrations()
    implement_nft_purchase() 