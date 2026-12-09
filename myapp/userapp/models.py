from django.db import models

class User(models.Model):
    id = models.BigAutoField(primary_key=True)
    username = models.CharField(max_length=20)
    email = models.EmailField(max_length=50)  # Use EmailField for email addresses

    def __str__(self):
        return f'{self.username}'    
    
    
class Orders(models.Model):
    CATEGORY_CHOICES = [
        ('Vegetable', 'Vegetable'),
        ('Fruit', 'Fruit'),
        ('Juices', 'Juices'),
        ('Drieds','Drieds')
    ]
    
    oid = models.AutoField(primary_key=True)
    image = models.ImageField(upload_to='order_images/', blank=True, null=True)
    fname = models.CharField(max_length=100)
    lname = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=0)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, blank=True, null=True)
    addr = models.TextField()

    def __str__(self):
        return f"{self.fname} {self.lname}"
