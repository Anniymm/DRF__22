from django.urls import path
from .views import *  


urlpatterns = [
    path("caregories/", CategoryListView.as_view(), name="category_list"),
    path("items/", ItemListView.as_view(), name="item_list"),
    path("items/<int:pk>", ItemDetailView.as_view(), name="item_detail"),
    path("items/<int:pk>/reviews", ReviewListCreateView.as_view(), name="review-list-create"),
    path("reviews/<int:pk>", ReviewDetailView.as_view(), name="review-list"),
    path("cart/", CartView.as_view(), name="cart-list"),
    path("cart/add/", CartEntryAddView.as_view(), name="cart-add"),
    path("cart/entries/<int:pk>/", CartEntryUpdateDeleteView.as_view(), name='cart-entry-details'), 
]
