import os
import django
import sqlite3
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

def check_balances():
    # Connect to the database
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    
    try:
        # Get wallet balance
        cursor.execute("""
            SELECT auth_user.id, auth_user.username, accounts_wallet.balance
            FROM auth_user
            JOIN accounts_wallet ON auth_user.id = accounts_wallet.user_id
            WHERE auth_user.id = 1  -- Assuming user ID 1 is the current user
        """)
        wallet_data = cursor.fetchone()
        
        if wallet_data:
            user_id, username, wallet_balance = wallet_data
            print(f"User ID: {user_id}")
            print(f"Username: {username}")
            print(f"Wallet Balance: {wallet_balance}")
        else:
            print("Wallet not found")
            
        # Get profile balance
        cursor.execute("""
            SELECT auth_user.id, auth_user.username, accounts_userprofile.balance
            FROM auth_user
            JOIN accounts_userprofile ON auth_user.id = accounts_userprofile.user_id
            WHERE auth_user.id = 1  -- Assuming user ID 1 is the current user
        """)
        profile_data = cursor.fetchone()
        
        if profile_data:
            user_id, username, profile_balance = profile_data
            print(f"Profile Balance: {profile_balance}")
        else:
            print("Profile not found")
            
        # Fix the profile balance to match wallet balance
        if wallet_data and profile_data:
            cursor.execute("""
                UPDATE accounts_userprofile
                SET balance = ?
                WHERE user_id = ?
            """, (wallet_balance, user_id))
            
            print(f"\nFixed profile balance to match wallet balance: {wallet_balance}")
            conn.commit()
            print("Changes committed successfully")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    check_balances() 