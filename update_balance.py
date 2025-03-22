import os
import django
import sqlite3
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

def update_user_balance():
    # Connect to the database
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    
    try:
        # Set the balance to update
        new_balance = 200.00
        user_id = 1  # Assuming user ID 1 is the current user
        
        # Update wallet balance
        cursor.execute("""
            UPDATE accounts_wallet
            SET balance = ?
            WHERE user_id = ?
        """, (new_balance, user_id))
        
        # Update profile balance
        cursor.execute("""
            UPDATE accounts_userprofile
            SET balance = ?
            WHERE user_id = ?
        """, (new_balance, user_id))
        
        # Verify wallet balance
        cursor.execute("""
            SELECT auth_user.username, accounts_wallet.balance
            FROM auth_user
            JOIN accounts_wallet ON auth_user.id = accounts_wallet.user_id
            WHERE auth_user.id = ?
        """, (user_id,))
        wallet_data = cursor.fetchone()
        
        # Verify profile balance
        cursor.execute("""
            SELECT auth_user.username, accounts_userprofile.balance
            FROM auth_user
            JOIN accounts_userprofile ON auth_user.id = accounts_userprofile.user_id
            WHERE auth_user.id = ?
        """, (user_id,))
        profile_data = cursor.fetchone()
        
        if wallet_data and profile_data:
            username, wallet_balance = wallet_data
            _, profile_balance = profile_data
            
            print(f"User: {username}")
            print(f"Updated Wallet Balance: {wallet_balance}")
            print(f"Updated Profile Balance: {profile_balance}")
            
            conn.commit()
            print("\nChanges committed successfully")
        else:
            print("User data not found")
            conn.rollback()
            
    except Exception as e:
        print(f"Error: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    update_user_balance() 