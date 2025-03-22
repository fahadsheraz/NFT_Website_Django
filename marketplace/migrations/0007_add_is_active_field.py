from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0006_add_is_featured_field'),
    ]

    operations = [
        migrations.RunSQL(
            sql="ALTER TABLE marketplace_nft ADD COLUMN is_active BOOLEAN DEFAULT 1;",
            reverse_sql="ALTER TABLE marketplace_nft DROP COLUMN is_active;"
        ),
    ] 