import os
import django
import sqlite3

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

def fix_database():
    # Connect to the database
    db_path = 'db.sqlite3'  # Path to your SQLite database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("Connected to database")
    
    try:
        # 1. Check if the NFTCategory table exists and has records
        cursor.execute("SELECT COUNT(*) FROM marketplace_nftcategory")
        category_count = cursor.fetchone()[0]
        print(f"Found {category_count} categories in marketplace_nftcategory")
        
        # 2. Check what NFT records exist and what categories they reference
        cursor.execute("SELECT id, name, category_id FROM marketplace_nft")
        nfts = cursor.fetchall()
        print(f"Found {len(nfts)} NFTs in marketplace_nft")
        
        # 3. Create required categories if they don't exist
        required_categories = set()
        for nft_id, nft_name, category_id in nfts:
            if category_id:
                required_categories.add(category_id)
        
        print(f"Need to ensure {len(required_categories)} categories exist")
        
        for category_id in required_categories:
            # Check if category exists
            cursor.execute("SELECT COUNT(*) FROM marketplace_nftcategory WHERE id = ?", (category_id,))
            if cursor.fetchone()[0] == 0:
                # Category doesn't exist, create it
                category_name = f"Category {category_id}"
                cursor.execute(
                    "INSERT INTO marketplace_nftcategory (id, name, description) VALUES (?, ?, ?)",
                    (category_id, category_name, f"Auto-created category {category_id}")
                )
                print(f"Created missing category with ID {category_id}")
        
        # 4. Update the NFTCategory IDs if needed
        cursor.execute("SELECT MAX(id) FROM marketplace_nftcategory")
        max_category_id = cursor.fetchone()[0] or 0
        
        # 5. Create default categories if none exist
        if category_count == 0:
            default_categories = [
                (1, 'Art'), 
                (2, 'Collectibles'),
                (3, 'Music'),
                (4, 'Photography'),
                (5, 'Sports'),
                (6, 'GameAssets'),
                (7, 'Virtual Worlds')
            ]
            
            for cat_id, cat_name in default_categories:
                cursor.execute(
                    "INSERT INTO marketplace_nftcategory (id, name, description) VALUES (?, ?, ?)",
                    (cat_id, cat_name, f"Collection of {cat_name} NFTs")
                )
            print(f"Created {len(default_categories)} default categories")
        
        # 6. Fix the is_active column in the NFT table
        try:
            # Check if is_active column exists
            cursor.execute("SELECT is_active FROM marketplace_nft LIMIT 1")
        except sqlite3.OperationalError:
            # Column doesn't exist, add it
            cursor.execute("ALTER TABLE marketplace_nft ADD COLUMN is_active BOOLEAN DEFAULT 1")
            print("Added is_active column to marketplace_nft")
        
        # 7. Fix the profit_rate column in the NFT table
        try:
            # Check if profit_rate column exists
            cursor.execute("SELECT profit_rate FROM marketplace_nft LIMIT 1")
        except sqlite3.OperationalError:
            # Column doesn't exist, add it
            cursor.execute("ALTER TABLE marketplace_nft ADD COLUMN profit_rate DECIMAL(5,2) DEFAULT 5.0")
            print("Added profit_rate column to marketplace_nft")
        
        # Commit all changes
        conn.commit()
        print("Database fixed successfully!")
        
    except Exception as e:
        print(f"Error fixing database: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    fix_database() 