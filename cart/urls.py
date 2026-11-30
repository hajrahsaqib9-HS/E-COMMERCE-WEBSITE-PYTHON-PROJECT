
from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [

    path('', views.cart_view, name='cart'),

    path('add/<str:product_id>/', views.add_to_cart, name='add_to_cart'),

    path(
        'complete-pending-add/',
        views.complete_pending_add,
        name='complete_pending_add'
    ),

    path('update/<str:product_id>/', views.update_quantity, name='update_quantity'),

    path('remove/<str:product_id>/', views.remove_from_cart, name='remove_from_cart'),

    path('checkout/', views.checkout_view, name='checkout'),

]
