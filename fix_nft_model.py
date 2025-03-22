import os
import django
import sqlite3
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

from django.db import connection
from django.contrib.auth.models import User
from marketplace.models import NFT, NFTCategory

def debug_nft_purchase():
    # Connect to the database
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    
    try:
        # Check NFT 8 details
        cursor.execute("""
            SELECT id, name, price, status, category_id, profit_rate, is_active 
            FROM marketplace_nft 
            WHERE id = 8
        """)
        nft_data = cursor.fetchone()
        
        if nft_data:
            nft_id, name, price, status, category_id, profit_rate, is_active = nft_data
            print(f"NFT ID: {nft_id}")
            print(f"Name: {name}")
            print(f"Price: {price}")
            print(f"Status: {status}")
            print(f"Category ID: {category_id}")
            print(f"Profit Rate: {profit_rate}")
            print(f"Is Active: {is_active}")
        else:
            print("NFT with ID 8 not found")
            
        # Get user profile balance
        cursor.execute("""
            SELECT auth_user.id, auth_user.username, accounts_userprofile.balance
            FROM auth_user
            JOIN accounts_userprofile ON auth_user.id = accounts_userprofile.user_id
            WHERE auth_user.id = 1  -- Assuming user ID 1 is the current user
        """)
        user_data = cursor.fetchone()
        
        if user_data:
            user_id, username, balance = user_data
            print(f"\nUser ID: {user_id}")
            print(f"Username: {username}")
            print(f"Profile Balance: {balance}")
            
            # Check if NFT price is properly formatted for comparison
            print("\nComparison:")
            print(f"Profile Balance (Decimal): {Decimal(str(balance))}")
            print(f"NFT Price (Decimal): {Decimal(str(price))}")
            print(f"Balance >= Price? {Decimal(str(balance)) >= Decimal(str(price))}")
            
            # Check what type of data these values are
            print(f"\nType of balance: {type(balance)}")
            print(f"Type of price: {type(price)}")
        else:
            print("User not found")
            
        # Try to fix the issue
        try:
            # Ensure NFT has all required columns with proper values
            cursor.execute("""
                UPDATE marketplace_nft
                SET 
                    profit_rate = 5.0,
                    is_active = 1
                WHERE id = 8
            """)
            print("\nFixed NFT 8 with profit_rate=5.0 and is_active=1")
            
            # Check for errors in the column types
            cursor.execute("PRAGMA table_info(marketplace_nft)")
            columns = cursor.fetchall()
            print("\nmarketplace_nft columns:")
            for col in columns:
                print(f"Column: {col[1]}, Type: {col[2]}, NotNull: {col[3]}, DefaultValue: {col[4]}")
            
            conn.commit()
            print("\nChanges committed successfully")
            
        except Exception as e:
            print(f"Error fixing NFT: {str(e)}")
            conn.rollback()
            
    except Exception as e:
        print(f"Error: {str(e)}")
    finally:
        conn.close()

if __name__ == "__main__":
    debug_nft_purchase() 