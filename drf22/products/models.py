from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator


User = get_user_model() 



class Category(models.Model):
    name = models.CharField(max_length=255)

    # URL-ში რომ პირდაპირ კატეგორიის სახელი წავიღოთ
    slug = models.SlugField(unique=True)   # www.store.ge/food/

    class Meta:
        # ადმინ პანელშ რომ სწორად ეწეროს
        verbose_name_plural = "Categories"   #Categorys

    def __str__(self):
        return self.name


class Item(models.Model):
    name = models.CharField(max_length=255)
    brief_description = models.CharField(max_length=500)
    details = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="items/", blank=True, null=True)

    # SET_NULL - თუ კატეგორია წაიშლება პროდუქტი რომ შენარჩუნდეს 
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="items",  # category.items.all() რომ გვქონდეს წვდომა
    )

    created_at = models.DateTimeField(auto_now_add=True) 
    updated_at = models.DateTimeField(auto_now=True) 

    # მეთოდებს რომ როგორც ატრიბუტებს ისე მივწვდეთ
    # item.average_rating
    @property
    def average_rating(self):    # .average_rating
        # საშუალო რეიტინგი - 
        reviews = self.reviews.all()
        if not reviews.exists():
            return 0
        return round(sum(r.rating for r in reviews) / reviews.count(), 1)

    @property
    def review_count(self):   # review_count
        return self.reviews.count()

    def __str__(self):
        return self.name



class Review(models.Model):
    RATING_CHOICES = [(i, i) for i in range(1, 6)]

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="reviews")
    full_name = models.CharField(max_length=255)

    # 1–5  DB და form level-სთვის)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        choices=RATING_CHOICES,
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Sახალი რივიუები რომ დასაწყისში გვანახოს 
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} — {self.item.name} ({self.rating}★)"


class Cart(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="cart",  # წვდომა გვექნება request.user.cart
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart ({self.user})"

    @property
    def total_price(self):
        return sum(entry.subtotal for entry in self.entries.all()) # 


class CartEntry(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="entries")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="cart_entries")
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # ამით უნდა ვუთხრათ რომ იგივე კალათისთის აითემები ცალ-ცალკე არ გამოჩნდდეს 
        unique_together = ("cart", "item")

    @property
    def subtotal(self):
        return self.item.price * self.quantity  # 5 * 1.5

    def __str__(self):
        return f"{self.quantity}× {self.item.name} in cart {self.cart_id}"