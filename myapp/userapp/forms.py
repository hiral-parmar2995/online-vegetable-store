from django import forms
from .models import User, Orders 

class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = '__all__'
        labels = {
            'id': 'ID',
            'username': 'Username',
            'email': 'Email'
        }
        widgets = {
            'id': forms.NumberInput(attrs={'placeholder': 'e.g. 101'}),
            'username': forms.TextInput(attrs={'placeholder': 'e.g. Prosentjeet'}),
            'email': forms.EmailInput(attrs={'placeholder': 'e.g. abc@xyz.com'}),
        }


class OrderForm(forms.ModelForm):
    class Meta:
        model = Orders
        fields = '__all__'
        labels = {
            'oid': 'Order_Id',
            'fname': 'Product_Name',
            'lname': 'Product_Place',
            'price': 'Product_Price',
            'category': 'Product_Category',  # updated field name
            'image': 'Image',
            'addr': 'Description'  # corrected typo
        }
        widgets = {
            'oid': forms.NumberInput(attrs={'placeholder': 'e.g. 101'}),
            'fname': forms.TextInput(attrs={'placeholder': 'e.g. Apple'}),
            'lname': forms.TextInput(attrs={'placeholder': 'e.g. Kashmir'}),
            'price': forms.NumberInput(attrs={'placeholder': 'e.g. 10000'}),
            'category': forms.Select(),  # updated widget
            'addr': forms.Textarea(attrs={'placeholder': 'e.g. Fresh and healthy'}),
        }


class CSVUploadForm(forms.Form):
    file = forms.FileField()