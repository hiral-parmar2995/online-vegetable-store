from django.urls import path 
from . import views as demoappcontroller

urlpatterns = [    
    path('', demoappcontroller.index, name="index"),
    path('about', demoappcontroller.about, name="about"),
    path('wishlist', demoappcontroller.wishlist, name="wishlist"),
    path('checkout', demoappcontroller.checkout, name="checkout"),
    path('add-to-wishlist/<int:order_id>/', demoappcontroller.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:order_id>/',demoappcontroller.remove_from_wishlist, name='remove_from_wishlist'),
    path('shop/', demoappcontroller.shop, name='shop'),
    path('order/<int:order_id>/', demoappcontroller.product_details, name='single_pro'),
    path('profile/',demoappcontroller.profile_view, name='profile'),
    path('contact', demoappcontroller.contact, name="contact"),
    path('add-to-cart/<int:order_id>/', demoappcontroller.add_to_cart, name='add_to_cart'),
    path('cart/',demoappcontroller.cart, name='cart'),
    path('checkout/', demoappcontroller.checkout_view, name='checkout'),
    path('category/<str:categorys>/', demoappcontroller.category_view, name='category_view'),
    path('single_pro/', demoappcontroller.single_pro_view, name='single_pro_default'), 
    path('cart/update_quantity/', demoappcontroller.update_quantity, name='update_quantity'),
    path('cart/remove/<int:order_id>/', demoappcontroller.remove_from_cart, name='remove_from_cart'),
    path('checkout/', demoappcontroller.checkout_view, name='checkout_view'),
    path('download_bill/<int:order_id>/',demoappcontroller.download_bill, name='download_bill'),
    path('order-history/', demoappcontroller.order_history_view, name='order_history'),
]   