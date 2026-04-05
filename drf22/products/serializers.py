from rest_framework import serializers
from .models import Cart, CartEntry, Item, Category, Review   # *

# serializerebi ----- models
# views ----> serializerebze

# class modelnameSerializer(serializers.ModelSerializer):
# model, fields, extra_kwargs

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        # aq rasac etyvit is gajeisondeba
        fields = ["id", "full_name", "rating", "text", "created_at"]
        read_only_fields = ["id", "created_at"]


# home-pageze rasac achvenebs  
class ItemListSerializer(serializers.ModelSerializer):
    # rac modelshi fieldebad ar maqvs ase garet und davtovo
    average_rating = serializers.FloatField(read_only=True)
    review_count = serializers.IntegerField(read_only = True)

    class Meta:
        model = Item
        fields = ["id", "name", "brief_description", "price", "image", "average_rating", "review_count"] # ყველას მოიცავს, ყველა ფილდს რაც აითემ მოდელს აქვს 


class ItemDetailSerializer(serializers.ModelSerializer):
    # rac modelshi fieldebad ar maqvs ase garet und davtovo
    average_rating = serializers.FloatField(read_only=True)
    review_count = serializers.IntegerField(read_only = True)

    # reviewbis jsonc davakavshirot da egec gvachvenos
    reviews = ReviewSerializer(many=True, read_only=True )

    class Meta:
        model = Item
        fields = ["id", "name", "brief_description", "details",  "price", "image", "average_rating", "review_count", "reviews"] # ყველას მოიცავს, ყველა ფილდს რაც აითემ მოდელს აქვს 
        read_only_fields = ["id"]


class CartEntrySerializer(serializers.ModelSerializer):
    items = ItemListSerializer(read_only=True)
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = CartEntry
        fields = ["id", 'items', "quantity", "subtotal"]
                           


class CartSerializer(serializers.ModelSerializer):
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    entries = CartEntrySerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = ["id", "total_price", "entries"]

# id - 1, 2, ....45
# guid - uuid