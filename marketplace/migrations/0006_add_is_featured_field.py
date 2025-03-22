from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0002_nft_previous_owner_alter_nft_status'),
    ]

    operations = [
        migrations.RunSQL(
            sql="ALTER TABLE marketplace_nft ADD COLUMN is_featured BOOLEAN DEFAULT 0;",
            reverse_sql="ALTER TABLE marketplace_nft DROP COLUMN is_featured;"
        ),
    ] 