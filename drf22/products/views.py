from rest_framework.pagination import PageNumberPagination
import django_filters
from rest_framework import generics, status
from .serializers import * 
from .models import *

from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response 
# pagination, filtering, views 


# konkurentulad rom ekveteba procesebi - async 
# pagination
class StandartPagination(PageNumberPagination):
    page_size = 10
    # /products?page_num
    page_size_query_param = "page_size"  
    max_page_size = 40


class ItemFilters(django_filters.FilterSet):
    # category=<slug> 
    # min_price   price>=N
    # max_price   price<=N

    category = django_filters.CharFilter(field_name="category__slug")
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr="lte")


class CategoryListView(generics.ListAPIView): # ListAPIView - yvelaferi
   
    class _CategorySerializer(serializers.ModelSerializer):
        class Meta:
            model = Category
            fields = ["id", "name", "slug"]

    queryset = Category.objects.all()
    serializer_class = _CategorySerializer
    permission_classes = [AllowAny]



class ItemListView(generics.ListAPIView):
    queryset = Item.objects.select_related("category").all()
    serializer_class = ItemListSerializer
    pagination_class = StandartPagination
    permission_classes = [AllowAny]

    filterset_class = ItemFilters
    search_fields = ["name", "brief_description"]
    ordering_fields = ["price", "created_at", "name"]
    ordering = ["-created_at"]



class ItemDetailView(generics.RetrieveAPIView): # 1 cali konkretuli
    queryset = Item.objects.select_related("category").prefetch_related("reviews")
    serializer_class = ItemDetailSerializer
    permission_classes = [AllowAny]


# rewies views 
class ReviewListCreateView(generics.ListCreateAPIView): # ListCreateAPIView - post da get
    # post, get
    serializer_class = ReviewSerializer
    pagination_class = StandartPagination
    ordering_fields = ["created_at", "rating"]
    ordering = ['-created_at']

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    # get
    def get_queryset(self):
        return Review.objects.filter(item_id = self.kwargs["item_pk"])
    
    # post
    def perform_create(self, serializer):
       item = generics.get_object_or_404(Item, pk=self.kwargs["item_pk"])
       serializer.save(item=item)



class ReviewDetailView(generics.RetrieveDestroyAPIView): # RetrieveDestroyAPIView - get, delete 
    # get, delete 
    serializer_class = ReviewSerializer
    queryset = Review.objects.all()

    def get_permissions(self):
        if self.request.method == "DELETE":
            return [IsAuthenticated()]
        return [AllowAny()]

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_staff:
           return Response({"details": "only admin can delete review"}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

# 200 OK 
# 201 created - post
# 404 not found
# 500 internal server error
# 403 forbidden   

# cart
class CartView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        return cart
    

class CartEntryAddView(generics.CreateAPIView): # CreateAPIView - post
    serializer_class = CartEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        cart, _ = Cart.objects.get_or_create(user = request.user)
        item = generics.get_object_or_404(Item, pk=request.data.get("item"))
        quantity = int(request.data.get("quantity", 1))

        entry, created = CartEntry.objects.get_or_create(cart=cart, item=item)
        if not created:
            entry.quantity += quantity
        else:
            entry.quantity = quantity

        entry.save()
        return Response(self.get_serializer(entry).data,
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
                )

class CartEntryUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView): #RetrieveUpdateDestroyAPIView - get(pk), update, delete
    # get, delete, patch
    serializer_class = CartEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartEntry.objects.filter(cart__user = self.request.user)


