from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import JsonResponse
from django.db import connection
from django.contrib.auth import get_user_model
from rest_framework import generics, permissions
from .models import NFT, NFTCategory, NFTListing, NFTOffer, NFTTransaction, Category
from .serializers import NFTSerializer, NFTDetailSerializer
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from dashboard.models import Notification, UserActivity
from accounts.models import Wallet

def marketplace(request):
    """
    Display the marketplace homepage with NFTs and categories
    """
    categories = NFTCategory.objects.all()
    
    # Use raw queries to avoid ORM issues with missing fields
    with connection.cursor() as cursor:
        # Get available NFTs
        cursor.execute("""
            SELECT id, name, description, image, price, category_id, creator_id, owner_id, status, created_at
            FROM marketplace_nft
            WHERE status = 'AVAILABLE'
            ORDER BY created_at DESC
        """)
        nft_data = cursor.fetchall()
        
        # Format the NFTs as objects with attributes
        nfts = []
        for nft_row in nft_data:
            nft = {
                'id': nft_row[0],
                'name': nft_row[1],
                'description': nft_row[2],
                'image': nft_row[3],
                'price': nft_row[4],
                'category': get_object_or_404(NFTCategory, id=nft_row[5]),
                'creator': get_object_or_404(get_user_model(), id=nft_row[6]),
                'owner': get_object_or_404(get_user_model(), id=nft_row[7]),
                'status': nft_row[8],
                'created_at': nft_row[9]
            }
            nfts.append(nft)
        
        # Get featured NFTs (just use first 3 available NFTs)
        featured_nfts = nfts[:3] if nfts else []
    
    context = {
        'nfts': nfts,
        'featured_nfts': featured_nfts,
        'categories': categories,
    }
    
    return render(request, 'marketplace/marketplace_simple.html', context)

def nft_detail(request, nft_id):
    """
    Display details of a specific NFT
    """
    # Use raw SQL to avoid ORM issues with missing fields
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, name, description, image, price, category_id, creator_id, owner_id, status, created_at
            FROM marketplace_nft
            WHERE id = %s
        """, [nft_id])
        nft_data = cursor.fetchone()
        
        if not nft_data:
            from django.http import Http404
            raise Http404("NFT does not exist")
        
        # Format the NFT as an object with attributes
        nft = {
            'id': nft_data[0],
            'name': nft_data[1],
            'description': nft_data[2],
            'image': nft_data[3],
            'price': nft_data[4],
            'category': get_object_or_404(NFTCategory, id=nft_data[5]),
            'creator': get_object_or_404(get_user_model(), id=nft_data[6]),
            'owner': get_object_or_404(get_user_model(), id=nft_data[7]),
            'status': nft_data[8],
            'created_at': nft_data[9]
        }
    
    # Check if the user has enough balance to buy the NFT
    wallet_has_enough_balance = False
    if request.user.is_authenticated:
        try:
            wallet = request.user.wallet
            wallet_has_enough_balance = wallet.balance >= float(nft['price'])
        except:
            wallet_has_enough_balance = False
    
    context = {
        'nft': nft,
        'wallet_has_enough_balance': wallet_has_enough_balance
    }
    
    return render(request, 'marketplace/nft_detail.html', context)

@staff_member_required
def create_nft(request):
    """
    Create a new NFT
    """
    if request.method == 'POST':
        # Process the form data and create NFT
        # ... implementation details
        messages.success(request, 'Your NFT has been created successfully!')
        return redirect('marketplace:my_nfts')
    
    categories = Category.objects.all()
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'marketplace/create_nft.html', context)

@staff_member_required
def edit_nft(request, nft_id):
    """
    Allow admin users to edit NFT details.
    """
    nft = get_object_or_404(NFT, id=nft_id)
    
    if request.method == 'POST':
        # Process form data and update NFT
        nft.name = request.POST.get('name')
        nft.description = request.POST.get('description')
        nft.price = request.POST.get('price')
        
        category_id = request.POST.get('category')
        nft.category = get_object_or_404(NFTCategory, id=category_id)
        
        if 'image' in request.FILES:
            nft.image = request.FILES['image']
        
        nft.save()
        
        messages.success(request, f'NFT "{nft.name}" has been updated successfully!')
        return redirect('marketplace:nft_detail', nft_id=nft.id)
    
    categories = NFTCategory.objects.all()
    context = {
        'nft': nft,
        'categories': categories,
    }
    
    return render(request, 'marketplace/edit_nft.html', context)

@staff_member_required
def delete_nft(request, nft_id):
    """
    Allow admin users to delete an NFT.
    """
    nft = get_object_or_404(NFT, id=nft_id)
    
    if request.method == 'POST':
        nft_name = nft.name
        nft.delete()
        messages.success(request, f'NFT "{nft_name}" has been deleted successfully!')
        return redirect('marketplace:home')
    
    context = {
        'nft': nft,
    }
    
    return render(request, 'marketplace/delete_nft.html', context)

@login_required
def buy_nft(request, nft_id):
    """
    Allow a user to purchase an NFT
    """
    try:
        nft = NFT.objects.get(id=nft_id)
    except NFT.DoesNotExist:
        messages.error(request, "NFT not found.")
        return redirect('marketplace:marketplace')
    
    # Get user wallet
    wallet, created = Wallet.objects.get_or_create(user=request.user)
    
    # Check if user already owns an NFT
    owned_nfts = NFT.objects.filter(owner=request.user, status='OWNED').count()
    
    # Validation checks
    if nft.status != 'AVAILABLE':
        messages.error(request, "This NFT is not available for purchase.")
        return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    if nft.owner == request.user:
        messages.error(request, "You cannot buy your own NFT.")
        return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    if wallet.balance < nft.price:
        messages.error(request, f"Insufficient balance. You need ${nft.price} to purchase this NFT.")
        return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Record the transaction
                transaction_obj = NFTTransaction.objects.create(
                    nft=nft,
                    buyer=request.user,
                    seller=nft.owner,
                    price=nft.price,
                    transaction_type='PURCHASE',
                    status='COMPLETED'
                )
                
                # Update buyer's balance
                wallet.balance -= nft.price
                wallet.save()
                
                # Update seller's balance
                seller_wallet, created = Wallet.objects.get_or_create(user=nft.owner)
                seller_wallet.balance += nft.price
                seller_wallet.save()
                
                # Update NFT ownership
                previous_owner = nft.owner
                nft.previous_owner = previous_owner
                nft.owner = request.user
                nft.status = 'OWNED'
                nft.save()
                
                # Use raw SQL to ensure the NFT status is correctly updated
                with connection.cursor() as cursor:
                    cursor.execute("""
                        UPDATE marketplace_nft 
                        SET status = 'OWNED', owner_id = %s, previous_owner_id = %s 
                        WHERE id = %s
                    """, [request.user.id, previous_owner.id, nft_id])
                
                # Create Investment for NFT profit tracking
                profit_rate = 5.0  # 5% monthly return for NFTs
                daily_profit = (nft.price * Decimal(profit_rate / 100)) / Decimal(30)  # Monthly profit divided by 30 days
                
                # Create an investment record for the NFT
                from investments.models import Investment, Profit
                investment = Investment.objects.create(
                    user=request.user,
                    amount=nft.price,
                    plan_name=f"NFT: {nft.name}",
                    profit_rate=profit_rate,
                    status='ACTIVE',
                    nft=nft
                )
                
                # Create initial profit for the investment
                Profit.objects.create(
                    investment=investment,
                    amount=daily_profit,
                    created_at=timezone.now()
                )
                
                # Create notification for the buyer
                Notification.objects.create(
                    user=request.user,
                    title=f"NFT Purchase Complete",
                    message=f"You have successfully purchased {nft.name} for ${nft.price}.",
                    category='TRANSACTION'
                )
                
                # Create notification for the seller
                Notification.objects.create(
                    user=previous_owner,
                    title=f"NFT Sold",
                    message=f"Your NFT {nft.name} has been sold for ${nft.price}.",
                    category='TRANSACTION'
                )
                
                # Log user activity
                UserActivity.objects.create(
                    user=request.user,
                    activity_type='PURCHASE',
                    description=f"Purchased NFT {nft.name} for ${nft.price}"
                )
                
                messages.success(request, f"You have successfully purchased {nft.name} for ${nft.price}.")
                return redirect('marketplace:my_nfts')
        
        except Exception as e:
            messages.error(request, f"Error processing your purchase: {str(e)}")
            return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    context = {
        'nft': nft,
        'wallet_balance': wallet.balance
    }
    
    return render(request, 'marketplace/buy_nft.html', context)

@login_required
def sell_nft(request, nft_id):
    """
    Allow NFT owners to list their NFT for sale.
    """
    nft = get_object_or_404(NFT, id=nft_id)
    
    # Check if the user is the owner of the NFT
    if nft.owner != request.user:
        messages.error(request, "You don't have permission to sell this NFT.")
        return redirect('marketplace:nft_detail', nft_id=nft.id)
    
    if request.method == 'POST':
        price = request.POST.get('price')
        
        # Update NFT status and price
        nft.status = 'AVAILABLE'
        nft.price = price
        nft.save()
        
        # Create a listing
        NFTListing.objects.create(
            nft=nft,
            seller=request.user,
            price=price,
            status='ACTIVE'
        )
        
        messages.success(request, f'Your NFT "{nft.name}" has been listed for sale!')
        return redirect('marketplace:nft_detail', nft_id=nft.id)
    
    context = {
        'nft': nft,
    }
    
    return render(request, 'marketplace/sell_nft.html', context)

@login_required
def make_offer(request, nft_id):
    """
    Allow users to make an offer on an NFT.
    """
    nft = get_object_or_404(NFT, id=nft_id)
    
    if request.method == 'POST':
        price = request.POST.get('price')
        
        # Create an offer
        NFTOffer.objects.create(
            nft=nft,
            buyer=request.user,
            price=price,
            status='PENDING'
        )
        
        messages.success(request, f'Your offer for "{nft.name}" has been submitted!')
        return redirect('marketplace:nft_detail', nft_id=nft.id)
    
    context = {
        'nft': nft,
    }
    
    return render(request, 'marketplace/make_offer.html', context)

@login_required
def accept_offer(request, offer_id):
    """
    Allow NFT owners to accept an offer.
    """
    offer = get_object_or_404(NFTOffer, id=offer_id)
    nft = offer.nft
    
    # Check if the user is the owner of the NFT
    if nft.owner != request.user:
        messages.error(request, "You don't have permission to accept this offer.")
        return redirect('marketplace:nft_detail', nft_id=nft.id)
    
    # Process the sale
    seller = nft.owner
    buyer = offer.buyer
    
    # Update user balances
    seller.profile.balance += float(offer.price)
    buyer.profile.balance -= float(offer.price)
    
    seller.profile.save()
    buyer.profile.save()
    
    # Update NFT ownership
    nft.owner = buyer
    nft.status = 'SOLD'
    nft.save()
    
    # Update offer status
    offer.status = 'ACCEPTED'
    offer.save()
    
    # Create a transaction record
    NFTTransaction.objects.create(
        nft=nft,
        seller=seller,
        buyer=buyer,
        transaction_type='SELL',
        price=offer.price,
        status='COMPLETED'
    )
    
    messages.success(request, f'You have accepted the offer for "{nft.name}"!')
    return redirect('marketplace:my_nfts')

@login_required
def reject_offer(request, offer_id):
    """
    Allow NFT owners to reject an offer.
    """
    offer = get_object_or_404(NFTOffer, id=offer_id)
    nft = offer.nft
    
    # Check if the user is the owner of the NFT
    if nft.owner != request.user:
        messages.error(request, "You don't have permission to reject this offer.")
        return redirect('marketplace:nft_detail', nft_id=nft.id)
    
    # Update offer status
    offer.status = 'REJECTED'
    offer.save()
    
    messages.success(request, f'You have rejected the offer for "{nft.name}".')
    return redirect('marketplace:nft_detail', nft_id=nft.id)

def categories_list(request):
    """
    Display a list of all NFT categories.
    """
    categories = NFTCategory.objects.all()
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'marketplace/categories.html', context)

def category_detail(request, category_id):
    """
    Display NFTs in a specific category.
    """
    category = get_object_or_404(NFTCategory, id=category_id)
    nfts = NFT.objects.filter(category=category, status='AVAILABLE')
    
    context = {
        'category': category,
        'nfts': nfts,
    }
    
    return render(request, 'marketplace/category_detail.html', context)

@login_required
def my_nfts(request):
    """
    Display the user's NFT collection
    """
    # Use raw SQL to get owned NFTs to avoid issues with ORM
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, name, description, image, price, category_id, creator_id, owner_id, status, profit_rate, created_at
            FROM marketplace_nft
            WHERE owner_id = %s AND status = 'OWNED'
        """, [request.user.id])
        columns = [col[0] for col in cursor.description]
        owned_nfts_raw = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # Format data for template
    formatted_owned_nfts = []
    for nft in owned_nfts_raw:
        # Calculate daily profit for each NFT
        nft_price = Decimal(nft['price'])
        profit_rate = Decimal(nft['profit_rate'] if 'profit_rate' in nft else 5.0)
        daily_profit = nft_price * (profit_rate / Decimal('100')) / Decimal('30')  # Monthly profit divided by 30 days
        
        formatted_owned_nfts.append({
            'id': nft['id'],
            'name': nft['name'],
            'description': nft['description'],
            'image': nft['image'],
            'price': nft_price,
            'daily_profit': daily_profit,
            'profit_rate': profit_rate,
            'category_id': nft['category_id'],
            'creator_id': nft['creator_id'],
            'owner_id': nft['owner_id'],
            'status': nft['status'],
            'created_at': nft['created_at'],
            'is_for_sale': False
        })
    
    # Get created NFTs for admin users
    created_nfts = []
    if request.user.is_staff:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, name, description, image, price, category_id, creator_id, owner_id, status, created_at
                FROM marketplace_nft
                WHERE creator_id = %s
            """, [request.user.id])
            columns = [col[0] for col in cursor.description]
            created_nfts_raw = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Format created NFTs data
            for nft in created_nfts_raw:
                created_nfts.append({
                    'id': nft['id'],
                    'name': nft['name'],
                    'description': nft['description'],
                    'image': nft['image'],
                    'price': Decimal(nft['price']),
                    'category_id': nft['category_id'],
                    'creator_id': nft['creator_id'],
                    'owner_id': nft['owner_id'],
                    'status': nft['status'],
                    'created_at': nft['created_at'],
                    'is_for_sale': nft['status'] == 'AVAILABLE'
                })
    
    # Check if there are active investments for these NFTs
    # (This could be useful for showing profit info)
    from investments.models import Investment
    nft_investments = {}
    
    try:
        active_investments = Investment.objects.filter(
            user=request.user,
            status='ACTIVE'
        )
        
        for investment in active_investments:
            if hasattr(investment, 'nft') and investment.nft:
                nft_investments[investment.nft.id] = investment
    except Exception as e:
        # Handle any issues with the investment query
        print(f"Error fetching investments: {e}")
    
    context = {
        'owned_nfts': formatted_owned_nfts,
        'created_nfts': created_nfts,
        'nft_investments': nft_investments
    }
    
    return render(request, 'marketplace/my_nfts.html', context)

@login_required
def my_listings(request):
    """
    Display NFT listings created by the current user.
    """
    listings = NFTListing.objects.filter(seller=request.user)
    
    context = {
        'listings': listings,
    }
    
    return render(request, 'marketplace/my_listings.html', context)

@login_required
def my_offers(request):
    """
    Display offers made by the current user.
    """
    offers = NFTOffer.objects.filter(buyer=request.user)
    
    context = {
        'offers': offers,
    }
    
    return render(request, 'marketplace/my_offers.html', context)

# API Views
class NFTListAPIView(generics.ListAPIView):
    """
    API endpoint for listing NFTs.
    """
    queryset = NFT.objects.filter(status='AVAILABLE')
    serializer_class = NFTSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class NFTDetailAPIView(generics.RetrieveAPIView):
    """
    API endpoint for retrieving NFT details.
    """
    queryset = NFT.objects.all()
    serializer_class = NFTDetailSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
