from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.dashboard_view, name="home"),
    path('user-detail/', views.user_detail, name='user_detail'),
    path('user-edit/', views.user_edit, name='user_edit'),
    path('delete/<int:f_id>/', views.deleteView, name='delete_user'),
    path('order/', views.OrderFormView, name='order_url'),
    path('show/', views.showView, name='show_url'),
    path('show-edit/', views.show_edit, name='show_edit'),
    path('complaints/', views.complaints, name='complaints'),
    path('delete-order/<int:f_oid>/', views.deleteOrderView, name='delete_order'),
    path('update-order/<int:f_oid>/', views.updateView, name='update_order'),
    path('order_detail/', views.cart_view, name='order_detail'),
    path('order_edit/', views.order_edit, name='order_edit'),
    path('payment_detail/', views.order_view, name='payment_detail'),
    path('payment_edit/', views.order_edit, name='payment_edit'),
    path('admin_login/', views.admin_login, name='admin_login'),
    path('admin/logout/', views.admin_logout, name='logout'),
    path('complaints/', views.complaints, name="complaints"),
    path('wishlist-pro/', views.wishlist_view, name='wishlist_pro'),
    path('bulk-upload/', views.bulk_upload, name='bulk_upload'),
]
