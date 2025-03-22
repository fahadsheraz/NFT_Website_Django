import os
import django
from django.db import connection

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

def create_categories():
    # Define category names and ensure IDs
    categories = [
        (1, 'Art'),
        (2, 'Collectibles'),
        (3, 'DomainNames'),
        (4, 'Music'),
        (5, 'Photography'),
        (6, 'Sports'),
        (7, 'TradingCards'),
        (8, 'Utility'),
        (9, 'VirtualWorlds')
    ]
    
    # Create categories directly using SQL to bypass migration issues
    cursor = connection.cursor()
    
    # Check if the table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='marketplace_nftcategory';")
    if not cursor.fetchone():
        print("Table marketplace_nftcategory doesn't exist yet.")
        return
    
    # Get existing categories
    cursor.execute("SELECT id, name FROM marketplace_nftcategory;")
    existing_ids = {id for id, _ in cursor.fetchall()}
    
    # Insert missing categories
    created_count = 0
    for id, name in categories:
        if id not in existing_ids:
            try:
                # Add a category with a specific ID
                cursor.execute(
                    "INSERT INTO marketplace_nftcategory (id, name, description) VALUES (?, ?, ?)",
                    [id, name, f"Collection of {name} NFTs"]
                )
                created_count += 1
                print(f"Created category {name} with ID {id}")
            except Exception as e:
                print(f"Error creating category {name}: {str(e)}")
    
    connection.commit()
    print(f"Created {created_count} new NFT categories")

if __name__ == "__main__":
    create_categories()
    print("Done!") 