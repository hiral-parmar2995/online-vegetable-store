import csv
import io
from django.shortcuts import render, redirect ,get_object_or_404
from django.contrib.auth.models import User
from .forms import OrderForm
from .models import Orders
from user.forms import  LoginForm
from django.templatetags.static import static
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CSVUploadForm
from demoapp.models import Checkout, Wishlist,CartItem,Contact
# Existing views
def home(request):
    return render(request, "userapp/home.html")

def user_detail(request):
    users = User.objects.all()  # Fetch all users from the auth_user table
    context = {
        'users': users
    }
    return render(request, 'userapp/udetail.html', context)

def user_edit(request):
    users = User.objects.all()  # Fetch all users from the auth_user table
    context = {
        'users': users
    }
    return render(request, 'userapp/uedit.html', context)


def deleteView(request, f_id):
    try:
        user = User.objects.get(id=f_id)
        if request.method == 'GET':
            user.delete()
        return redirect('user_edit')
    except User.DoesNotExist:
        # Handle the case where the user does not exist
        return redirect('user_edit')

# Moved views from crudapp
def OrderFormView(request):
    form = OrderForm()
    if request.method == 'POST':
        form = OrderForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('show_url')
    return render(request, 'crudapp/order.html', {'form': form})

def showView(request):
    orders = Orders.objects.all()  # Retrieve all orders
    return render(request, 'crudapp/show.html', {'obj': orders})

def deleteOrderView(request, f_oid):
    obj = Orders.objects.get(oid=f_oid)
    if request.method == 'GET':
        obj.delete()
        return redirect('show_url')

def updateView(request, f_oid):
    order = get_object_or_404(Orders, oid=f_oid)  # Fetch the order by its ID
    form = OrderForm(instance=order)  # Load the existing order into the form

    if request.method == 'POST':
        # Include `request.FILES` for image uploads
        form = OrderForm(request.POST, request.FILES, instance=order)
        if form.is_valid():
            # Save the form data
            form.save()
            return redirect('show_url')  # Redirect after successful update

        # Check for image-related issues
        if not request.FILES and not order.image:  # Replace `image` with your model's image field name
            form.add_error('image', "Please upload an image.")  # Add a validation error if required

    return render(request, 'crudapp/update.html', {'form': form})

def show_edit(request):
    orders = Orders.objects.all()  # Retrieve all orders
    return render(request, 'crudapp/sedit.html', {'obj': orders})


def complaints(request):
    contacts = Contact.objects.all()  # Fetch all contact entries
    return render(request, 'userapp/complaint.html', {'contacts': contacts})

def order_detail(request):
    return render(request, 'userapp/order_detail.html')

def order_edit(request):
    return render(request, 'userapp/order_edit.html')

def payment_detail(request):
    return render(request, 'userapp/order_detail.html')

def payment_edit(request):
    return render(request, 'userapp/order_edit.html')

def admin_login(request):
     if request.user.is_authenticated:
        return redirect('home')
    
     if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid form data.")
     else:
        form = LoginForm()
     return render(request,'userapp/admin_login.html', {'form': form})


@login_required
def admin_logout(request):
    logout(request)
    return redirect('admin_login')

def bulk_upload(request):
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['file']

            if not csv_file.name.endswith('.csv'):
                return render(request, 'crudapp/bulkupload.html', {'form': form, 'error': 'This is not a CSV file.'})

            try:
                decoded_file = csv_file.read().decode('utf-8')
                io_string = io.StringIO(decoded_file)
                reader = csv.reader(io_string, delimiter=',')
                next(reader)  # Skip header row

                for row in reader:
                    print(f"Processing row: {row}")
                    try:
                        # Assuming the image filename is in row[0]
                        image_path = f'orders/{row[0]}'

                        Orders.objects.create(
                            image=image_path,
                            fname=row[1],
                            lname=row[2],
                            price=row[3],
                            addr=row[4],
                            category=row[5],
                        )
                    except Exception as e:
                        print(f"Failed to create order for row {row}: {e}")

                return redirect('show_url')

            except Exception as e:
                print(f"Error processing file: {e}")
                return render(request, 'crudapp/bulkupload.html', {'form': form, 'error': f'Error processing file: {e}'})

    else:
        form = CSVUploadForm()

    return render(request, 'crudapp/bulkupload.html', {'form': form})



def dashboard_view(request):
    # Retrieve the counts
    user_count = User.objects.count()
    product_count = Orders.objects.count()
    checkout_count = Checkout.objects.count()
    wishlist_count = Wishlist.objects.count()

    # Pass counts to the context
    context = {
        'user_count': user_count,
        'product_count': product_count,
        'checkout_count': checkout_count,
        'wishlist_count': wishlist_count,
    }

    return render(request, 'userapp/home.html', context)


def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('order')
    context = {'wishlist': wishlist_items}
    return render(request, 'userapp/wishlist_pro.html', context)

    


def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user) 
    return render(request, 'userapp/order_detail.html', {'cart_items': cart_items})

def order_view(request):
    checkouts = Checkout.objects.filter(user=request.user)
    return render(request, 'userapp/payment_detail.html', {'checkouts': checkouts})