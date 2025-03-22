import os
import django
import sqlite3

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

def fix_nft_collection():
    # Connect to the database
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    
    try:
        # Check NFT 8 status
        cursor.execute("""
            SELECT id, name, status, owner_id
            FROM marketplace_nft 
            WHERE id = 8
        """)
        nft_data = cursor.fetchone()
        
        if nft_data:
            nft_id, name, status, owner_id = nft_data
            print(f"NFT ID: {nft_id}")
            print(f"Name: {name}")
            print(f"Status: {status}")
            print(f"Owner ID: {owner_id}")
            
            # Get user ID
            cursor.execute("""
                SELECT id, username
                FROM auth_user
                WHERE id = 1
            """)
            user_data = cursor.fetchone()
            user_id, username = user_data if user_data else (None, None)
            
            print(f"User ID: {user_id}")
            print(f"Username: {username}")
            
            # Update NFT status and owner
            cursor.execute("""
                UPDATE marketplace_nft
                SET status = 'OWNED', owner_id = ?
                WHERE id = 8
            """, (user_id,))
            
            print(f"Updated NFT 8 status to OWNED and owner to {username}")
            
            # Check investment records
            cursor.execute("""
                SELECT id, user_id, nft_id, amount, status
                FROM investments_investment
                WHERE nft_id = 8 AND user_id = ?
            """, (user_id,))
            investment_data = cursor.fetchone()
            
            if investment_data:
                inv_id, inv_user_id, inv_nft_id, inv_amount, inv_status = investment_data
                print(f"Investment found: ID {inv_id}, Status: {inv_status}")
            else:
                print("No investment record found, creating one...")
                
                # Create investment record if missing
                from django.utils import timezone
                import uuid
                
                start_date = timezone.now()
                end_date = start_date + timezone.timedelta(days=30)
                
                cursor.execute("""
                    INSERT INTO investments_investment (
                        user_id, nft_id, amount, status, investment_id, start_date, end_date, 
                        created_at, updated_at, profit_rate, description
                    ) VALUES (
                        ?, ?, 50.00, 'ACTIVE', ?, ?, ?, datetime('now'), datetime('now'), 5.0,
                        'Investment in NFT: Tier1-Backers #1'
                    )
                """, (user_id, nft_id, str(uuid.uuid4()), start_date.isoformat(), end_date.isoformat()))
                
                print("Created new investment record")
            
            # Commit changes
            conn.commit()
            print("Changes committed successfully")
            
        else:
            print("NFT with ID 8 not found")
    
    except Exception as e:
        print(f"Error: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    fix_nft_collection() 