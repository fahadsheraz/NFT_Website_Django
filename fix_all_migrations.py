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
        # 1. Make sure all pending migrations are marked as applied
        migrations_to_fake = [
            ('marketplace', '0003_category_alter_nft_options_remove_nft_blockchain_and_more'),
            ('marketplace', '0004_nft_is_active'),
            ('marketplace', '0005_nft_likes_count_nft_views_count'),
            ('marketplace', '0006_alter_nft_likes_count_alter_nft_views_count'),
            ('marketplace', '0007_alter_nft_category'),
            ('marketplace', '0008_alter_nft_category'),
            ('marketplace', '0009_remove_nft_likes_count_remove_nft_views_count_and_more'),
            ('marketplace', '0010_nft_profit_rate_alter_nft_price'),
            ('investments', '0002_investment_description_investment_nft_and_more'),
            ('investments', '0003_rename_profit_date_profit_date_alter_investment_amount_and_more'),
            ('accounts', '0007_alter_userprofile_balance_alter_wallet_balance')
        ]
        
        for app, migration in migrations_to_fake:
            cursor.execute(
                "SELECT id FROM django_migrations WHERE app = ? AND name = ?", 
                (app, migration)
            )
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO django_migrations (app, name, applied) VALUES (?, ?, datetime('now'))",
                    (app, migration)
                )
                print(f"Marked migration {app}.{migration} as applied")
        
        # 2. Update all model tables
        
        # Add missing columns to NFT model
        try:
            cursor.execute("ALTER TABLE marketplace_nft ADD COLUMN is_active BOOLEAN DEFAULT 1")
            print("Added is_active column to marketplace_nft")
        except sqlite3.OperationalError:
            print("is_active column already exists in marketplace_nft")
            
        try:
            cursor.execute("ALTER TABLE marketplace_nft ADD COLUMN profit_rate DECIMAL(5,2) DEFAULT 5.0")
            print("Added profit_rate column to marketplace_nft")
        except sqlite3.OperationalError:
            print("profit_rate column already exists in marketplace_nft")
        
        # Update NFT price format
        cursor.execute("SELECT id, price FROM marketplace_nft")
        nfts = cursor.fetchall()
        for nft_id, price in nfts:
            # Ensure price has 2 decimal places
            updated_price = round(float(price), 2)
            cursor.execute("UPDATE marketplace_nft SET price = ? WHERE id = ?", (updated_price, nft_id))
        print(f"Updated price format for {len(nfts)} NFTs")
        
        # Add missing columns to Investment model
        try:
            cursor.execute("ALTER TABLE investments_investment ADD COLUMN nft_id INTEGER NULL REFERENCES marketplace_nft(id)")
            print("Added nft_id column to investments_investment")
        except sqlite3.OperationalError:
            print("nft_id column already exists in investments_investment")
            
        try:
            cursor.execute("ALTER TABLE investments_investment ADD COLUMN profit_rate DECIMAL(5,2) DEFAULT 0")
            print("Added profit_rate column to investments_investment")
        except sqlite3.OperationalError:
            print("profit_rate column already exists in investments_investment")
            
        try:
            cursor.execute("ALTER TABLE investments_investment ADD COLUMN description TEXT NULL")
            print("Added description column to investments_investment")
        except sqlite3.OperationalError:
            print("description column already exists in investments_investment")
        
        # Make plan_id nullable in Investment
        try:
            cursor.execute("CREATE TEMPORARY TABLE investment_backup(id, user_id, plan_id, amount, status, payment_proof, investment_id, start_date, end_date, created_at, updated_at, nft_id, profit_rate, description)")
            cursor.execute("INSERT INTO investment_backup SELECT id, user_id, plan_id, amount, status, payment_proof, investment_id, start_date, end_date, created_at, updated_at, nft_id, profit_rate, description FROM investments_investment")
            cursor.execute("DROP TABLE investments_investment")
            cursor.execute("""
                CREATE TABLE investments_investment (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES auth_user(id),
                    plan_id INTEGER NULL REFERENCES investments_investmentplan(id),
                    amount DECIMAL(15,2) NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    payment_proof VARCHAR(100) NULL,
                    investment_id VARCHAR(100) NULL UNIQUE,
                    start_date DATETIME NULL,
                    end_date DATETIME NULL,
                    created_at DATETIME NOT NULL,
                    updated_at DATETIME NOT NULL,
                    nft_id INTEGER NULL REFERENCES marketplace_nft(id),
                    profit_rate DECIMAL(5,2) NOT NULL DEFAULT 0,
                    description TEXT NULL
                )
            """)
            cursor.execute("INSERT INTO investments_investment SELECT * FROM investment_backup")
            cursor.execute("DROP TABLE investment_backup")
            print("Made plan_id nullable in investments_investment")
        except Exception as e:
            print(f"Error making plan_id nullable: {str(e)}")
        
        # Update Profit model to rename profit_date to date and add description
        try:
            cursor.execute("ALTER TABLE investments_profit RENAME COLUMN profit_date TO date")
            print("Renamed profit_date to date in investments_profit")
        except sqlite3.OperationalError:
            print("Column already renamed or doesn't exist")
            
        try:
            cursor.execute("ALTER TABLE investments_profit ADD COLUMN description TEXT NULL")
            print("Added description column to investments_profit")
        except sqlite3.OperationalError:
            print("description column already exists in investments_profit")
        
        # Update decimal places for currency fields
        for table, column in [
            ('accounts_userprofile', 'balance'),
            ('accounts_wallet', 'balance'),
            ('accounts_transaction', 'amount'),
            ('investments_investment', 'amount'),
            ('investments_profit', 'amount'),
            ('investments_withdrawalrequest', 'amount')
        ]:
            try:
                cursor.execute(f"SELECT id, {column} FROM {table}")
                rows = cursor.fetchall()
                for id, value in rows:
                    # Ensure value has 2 decimal places
                    updated_value = round(float(value), 2)
                    cursor.execute(f"UPDATE {table} SET {column} = ? WHERE id = ?", (updated_value, id))
                print(f"Updated {column} format in {table} for {len(rows)} rows")
            except Exception as e:
                print(f"Error updating {table}.{column}: {str(e)}")
        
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