from django.urls import path
from . import views

app_name = 'marketplace'

urlpatterns = [
    path('', views.marketplace, name='home'),
    path('nft/<int:nft_id>/', views.nft_detail, name='nft_detail'),
    path('nft/create/', views.create_nft, name='create_nft'),
    path('nft/<int:nft_id>/edit/', views.edit_nft, name='edit_nft'),
    path('nft/<int:nft_id>/delete/', views.delete_nft, name='delete_nft'),
    path('nft/<int:nft_id>/buy/', views.buy_nft, name='buy_nft'),
    path('nft/<int:nft_id>/sell/', views.sell_nft, name='sell_nft'),
    path('nft/<int:nft_id>/make-offer/', views.make_offer, name='make_offer'),
    path('nft/offer/<int:offer_id>/accept/', views.accept_offer, name='accept_offer'),
    path('nft/offer/<int:offer_id>/reject/', views.reject_offer, name='reject_offer'),
    path('categories/', views.categories_list, name='categories'),
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('my-nfts/', views.my_nfts, name='my_nfts'),
    path('my-listings/', views.my_listings, name='my_listings'),
    path('my-offers/', views.my_offers, name='my_offers'),
    path('api/nfts/', views.NFTListAPIView.as_view(), name='api_nfts'),
    path('api/nfts/<int:pk>/', views.NFTDetailAPIView.as_view(), name='api_nft_detail'),
] 