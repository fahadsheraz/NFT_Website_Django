import os
import sys
import shutil
import django
from decimal import Decimal

# Set up Django environment
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nft_investment_platform.settings')
django.setup()

from django.contrib.auth.models import User
from marketplace.models import NFT, NFTCategory, NFTTransaction
from django.core.files import File

def create_nfts():
    # Get admin user
    try:
        admin = User.objects.get(id=1)
        print(f"Found admin user: {admin.username}")
    except User.DoesNotExist:
        print("Admin user not found")
        return

    # Get categories
    categories = NFTCategory.objects.all()
    if not categories:
        print("No categories found")
        return
    
    print(f"Found {categories.count()} categories")

    # Create directory for NFT images if it doesn't exist
    os.makedirs('media/nft_images', exist_ok=True)

    # Copy images from static to media
    nft_images = ['nft1.svg', 'nft2.svg', 'nft3.svg']
    for img in nft_images:
        src = f'static/images/{img}'
        dst = f'media/nft_images/{img}'
        if not os.path.exists(dst):
            shutil.copy(src, dst)
            print(f'Copied {src} to {dst}')
        else:
            print(f'File {dst} already exists')

    # Create NFTs
    nft_data = [
        {
            'name': 'Cosmic Dreamscape',
            'description': 'A vibrant digital artwork depicting a surreal cosmic landscape with floating islands and ethereal light.',
            'price': Decimal('0.5'),
            'category': categories.get(name='Art'),
            'image_path': 'media/nft_images/nft1.svg'
        },
        {
            'name': 'Pixel Punk #42',
            'description': 'A unique collectible pixel art character with rare attributes and accessories.',
            'price': Decimal('0.75'),
            'category': categories.get(name='Collectibles'),
            'image_path': 'media/nft_images/nft2.svg'
        },
        {
            'name': 'Neon Wilderness',
            'description': 'A stunning photograph of an urban landscape transformed with neon lights and reflections.',
            'price': Decimal('0.3'),
            'category': categories.get(name='Photography'),
            'image_path': 'media/nft_images/nft3.svg'
        }
    ]

    created_nfts = []
    for data in nft_data:
        # Check if NFT with this name already exists
        if NFT.objects.filter(name=data['name']).exists():
            print(f"NFT with name '{data['name']}' already exists, skipping")
            continue
            
        with open(data['image_path'], 'rb') as img_file:
            nft = NFT(
                name=data['name'],
                description=data['description'],
                price=data['price'],
                category=data['category'],
                creator=admin,
                owner=admin,
                status='AVAILABLE'
            )
            nft.image.save(os.path.basename(data['image_path']), File(img_file))
            nft.save()
            created_nfts.append(nft)
            print(f'Created NFT: {nft.name}')
            
            # Create mint transaction
            NFTTransaction.objects.create(
                nft=nft,
                seller=admin,
                buyer=admin,
                transaction_type='MINT',
                price=data['price'],
                status='COMPLETED'
            )
            print(f'Created mint transaction for NFT: {nft.name}')

    print(f'Successfully created {len(created_nfts)} NFTs')

if __name__ == '__main__':
    create_nfts() 