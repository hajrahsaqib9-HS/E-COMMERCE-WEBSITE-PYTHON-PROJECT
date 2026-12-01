
from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),
]
