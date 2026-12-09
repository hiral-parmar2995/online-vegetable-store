from django.db import models
from userapp.models import Orders
from django.conf import settings
from django.contrib.auth.models import User

# Create your models here.



class Contact(models.Model):
    name = models.CharField(max_length=50)
    email = models.EmailField(max_length=50)
    subject = models.CharField(max_length=100)
    message = models.TextField()

    def __str__(self):
        return f"Contact from {self.name} - {self.subject}"
    

class Checkout(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.CharField(max_length=100)
    email = models.EmailField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=10)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Order {self.id} by {self.first_name} {self.last_name}'


class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Orders, on_delete=models.CASCADE) # Assuming Orders is your order model
    quantity = models.PositiveIntegerField(default=1)

    
    @property
    def total_price(self):
        return self.order.price * self.quantity
    
    def __str__(self):
        return f"{self.order.fname} - {self.quantity}"
    

class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Orders, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'order')

    def __str__(self):
        return f'{self.user.first_name} {self.user.last_name} - {self.order.fname}'
