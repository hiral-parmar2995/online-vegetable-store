from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.utils import timezone
from django.template.loader import get_template
from django.views.decorators.http import require_POST
from django import template
from xhtml2pdf import pisa
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
register = template.Library()
from decimal import Decimal
import stripe
from decimal import Decimal

# Correct import for User model
from django.contrib.auth.models import User  

# Import models
from userapp.models import Orders  # Assuming Orders belongs to userapp
from .models import CartItem,  Wishlist,Checkout # Assuming these models belong to the current app

# Import forms
from user.forms import ProfileUpdateForm, CustomPasswordChangeForm  # Forms from user app
from .forms import ContactForm,CheckoutForm # Forms from current app

# Views would go here, e.g., handling product details, cart operations, wishlist, etc.
from .models import Orders
from demoapp.models import Orders # Assuming your models are in 'myapp'
from django.contrib import messages
from django.http import JsonResponse

@login_required
def update_quantity(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        quantity = int(request.POST.get('quantity'))

        cart_item = get_object_or_404(CartItem, user=request.user, order__oid=order_id)
        cart_item.quantity = quantity
        cart_item.save()

        # Recalculate total price
        total_price = sum(item.order.price * item.quantity for item in CartItem.objects.filter(user=request.user))

        return JsonResponse({'total_price': total_price})
    

@login_required
def remove_from_wishlist(request, order_id):
    try:
        # Get the Wishlist item for the user
        wishlist_item = Wishlist.objects.get(user=request.user, order__oid=order_id)
        wishlist_item.delete()  # Remove the item from the wishlist
        messages.success(request, "Item removed from your wishlist!")
    except Wishlist.DoesNotExist:
        messages.error(request, "This item is not in your wishlist.")
    
    return redirect('wishlist')  # Redirect back to the wishlist page


@login_required
def add_to_cart(request, order_id):
    order = get_object_or_404(Orders, oid=order_id)
    quantity = request.POST.get('quantity', 1)  # Default to 1 if not provided
    cart_item, created = CartItem.objects.get_or_create(user=request.user, order=order)
    cart_item.quantity += int(quantity)  # Update the quantity
    cart_item.save()
    return redirect('cart')

@login_required
def cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.order.price * item.quantity for item in cart_items)
    delivery_charge = 0
    discount = 0
    total_price_with_delivery = total_price + delivery_charge - discount

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'delivery_charge': delivery_charge,
        'discount': discount,
        'total_price_with_delivery': total_price_with_delivery,
    }
    return render(request, 'demoapp/cart.html', context)

@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)  # Adjust this line as necessary
    total_price = sum(item.order.price * item.quantity for item in cart_items)
    cart_items_count = CartItem.objects.filter(user=request.user).count() if request.user.is_authenticated else 0


    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'cart_items_count': cart_items_count,
    }
    return render(request, 'demoapp/cart.html', context)

@login_required
def process_payment(request):
    stripe.api_key = settings.STRIPE_SECRET_KEY
    token = request.POST.get('stripeToken')
    total_price = request.POST.get('total_price')

    try:
        # Ensure total_price is a valid decimal
        amount_in_cents = int(float(total_price) * 100)

        charge = stripe.Charge.create(
            amount=amount_in_cents,
            currency='usd',
            description='Order Payment',
            source=token,
        )

        # Create a new order with the status 'Paid'
        Orders.objects.create(
            user=request.user,
            price=total_price,
            payment_status='Paid',
            # Include other necessary fields
        )
        messages.success(request, 'Payment successful! Your order has been placed.')
        return redirect('index')
    except stripe.error.StripeError as e:
        messages.error(request, f'Payment error: {str(e)}. Please try again.')
        return redirect('checkout')



@login_required
def add_to_wishlist(request, order_id):
    order = get_object_or_404(Orders, oid=order_id)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user, order=order)
    if created:
        messages.success(request, "Item added to your wishlist!")
    else:
        messages.info(request, "This item is already in your wishlist.")
    
    return redirect('wishlist') 


@login_required
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('order')
    context = {'wishlist': wishlist_items}
    return render(request, 'demoapp/wishlist.html', context)


def index(request): 
    orders = Orders.objects.all()
    return render(request, 'demoapp/index.html', {'orders': orders})
  

@login_required
def another_protected_view(request):
    return render(request, 'demoapp/another_view.html')

def about(request):
    data = {'Array': [1, 2, 3, 4, 5], 'Lastname': 'Parmar'} 
    return render(request, 'demoapp/about.html', data)

def checkout(request):
    if request.method == 'POST':
        # Capture form data
        firstname = request.POST['first_name']
        lastname = request.POST['last_name']
        country = request.POST['country']
        streetaddress = request.POST['address']
        apartment = request.POST.get('apartment', '')
        towncity = request.POST['city']
        postcodezip = request.POST['zip_code']
        phone = request.POST['phone']
        emailaddress = request.POST['emailaddress']

        # Retrieve cart items for the logged-in user (replace with your method of getting cart items)
        cart_items = CartItem.objects.filter(user=request.user)  # Assuming you have a user field in CartItem
        
        # Calculate totals
        subtotal = sum(item.product.price * item.quantity for item in cart_items)  # Replace with your price retrieval
        delivery_fee = 0.00  # Set your delivery fee logic here
        discount = 3.00  # Adjust discount logic if needed
        total = subtotal - discount + delivery_fee

        # Create a new Order instance
        order = Orders(
            firstname=firstname,
            lastname=lastname,
            country=country,
            streetaddress=streetaddress,
            apartment=apartment,
            towncity=towncity,
            postcodezip=postcodezip,
            phone=phone,
            emailaddress=emailaddress,
            subtotal=subtotal,
            delivery_fee=delivery_fee,
            discount=discount,
            total=total
        )
        
        order.save()  # Save the order to the database

        return redirect('success')  # Redirect to a success page

    # For GET requests, render checkout with cart details
    cart_items = CartItem.objects.filter(user=request.user)  # Fetch the cart items for the user
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    delivery_fee = 0.00  # Replace with actual delivery fee calculation
    discount = 3.00
    total = subtotal - discount + delivery_fee

    return render(request, 'demoapp/checkout.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'delivery_fee': delivery_fee,
        'discount': discount,
        'total': total,
    })

@login_required
def remove_from_cart(request, order_id):
    """Remove an item from the cart."""
    cart_item = get_object_or_404(CartItem, user=request.user, order__oid=order_id)
    cart_item.delete()
    messages.success(request, 'Item removed from your cart!')
    return redirect('cart')

@login_required
def single_pro_view(request, order_id=None):
    # If no order_id is provided, fetch the first order
    if order_id is None:
        first_order = Orders.objects.first()  # Fetch the first order
        if first_order is None:
            # Handle the case when there are no orders
            return render(request, 'demoapp/cart.html', {
                'order': None,
                'orders': [],
                'categories': [],
            })
        order_id = first_order.oid  # Use the ID of the first order

    # Fetch the specific order based on order_id
    order = get_object_or_404(Orders, oid=order_id)
    categories = Orders.objects.values_list('category', flat=True).distinct()

    # Get related orders excluding the current order
    related_orders = Orders.objects.filter(category=order.category).exclude(oid=order.oid)

    return render(request, 'demoapp/single_pro.html', {
        'order': order,
        'orders': related_orders,
        'categories': categories,
    })

@login_required
def shop(request):
    orders = Orders.objects.all()
    categories = Orders.objects.values_list('category', flat=True).distinct()
    context = {
        'orders': orders,
        'categories': categories,
    }
    return render(request, 'demoapp/shop.html', {'orders': orders})


def category_view(request, categorys):
    orders = Orders.objects.filter(category=categorys)
    return render(request, 'demoapp/category.html', {'orders': orders, 'categorys': categorys})

@login_required
def profile(request):
    return render(request, 'demoapp/profile.html')


@login_required
def profile_view(request):
    if request.method == 'POST':
        profile_form = ProfileUpdateForm(request.POST, instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user, data=request.POST)

        if 'profile_form' in request.POST:
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Your profile has been updated successfully!')
            else:
                messages.error(request, 'There was an error updating your profile. Please check the form and try again.')

        elif 'password_form' in request.POST:
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, request.user)  # Important to keep the user logged in after password change
                messages.success(request, 'Your password has been updated successfully!')
            else:
                messages.error(request, 'There was an error updating your password. Please check the form and try again.')

        return redirect('profile')

    else:
        profile_form = ProfileUpdateForm(instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user)

    context = {
        'profile_form': profile_form,
        'password_form': password_form,
   
    }
    return render(request, 'demoapp/profile.html', context)
@login_required
def checkout_view(request):
    """Handles the checkout process, calculating totals and rendering the checkout page."""
    cart_items = CartItem.objects.filter(user=request.user).select_related('order')  # Use select_related to optimize query
    
    # Calculate total price of cart items
    total_price = sum(Decimal(item.order.price) * item.quantity for item in cart_items)
    
    # Calculate any additional fees or discounts
    delivery_charge = Decimal('0.00')  # Replace with your logic
    discount = Decimal('0.00')  # Replace with your logic
    final_total = total_price + delivery_charge - discount

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'delivery_charge': delivery_charge,
        'discount': discount,
        'final_total': final_total,
    }
    
    return render(request, 'demoapp/checkout.html', context)


@login_required
def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent successfully!')
            return redirect('contact')
        else:
            messages.error(request, 'There was an error sending your message. Please try again.')
    else:
        form = ContactForm()
    
    return render(request, 'demoapp/contact.html', {'form': form})

@login_required
def product_details(request, order_id):
    order = get_object_or_404(Orders, oid=order_id)
    related_orders = Orders.objects.filter(category=order.category).exclude(oid=order.oid)  # Fetch related products by category
    return render(request, 'demoapp/single_pro.html', {
        'order': order,
        'orders': related_orders })


@login_required
@require_POST
def update_quantity(request):
    
    order_id = request.POST.get('order_id')
    quantity = int(request.POST.get('quantity', 1))

    cart_item = get_object_or_404(CartItem, user=request.user, order__oid=order_id)
    cart_item.quantity = quantity  # Update the quantity
    cart_item.save()

    # Calculate totals
    cart_items = CartItem.objects.filter(user=request.user)
    cart_subtotal = sum(item.order.price * item.quantity for item in cart_items)
    delivery_charge = 0  # Add your logic for delivery charges
    discount = 0  # Add your logic for discounts
    cart_total = cart_subtotal + delivery_charge - discount

    return JsonResponse({
        'cart_subtotal': cart_subtotal,
        'cart_total': cart_total,
    })



@register.filter
def get_cart_item(cart_items, order_id):
    for item in cart_items:
        if item.order.oid == order_id:
            return item
    return None


@login_required
def checkout_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    
    # Calculate total price of cart items
    total_price = sum(Decimal(item.order.price) * item.quantity for item in cart_items)

    # Determine delivery charge based on country
    delivery_charge = Decimal('0.00')
    user_country = request.POST.get('country')
    if user_country == "USA":
        delivery_charge = Decimal('5.00')
    elif user_country == "France":
        delivery_charge = Decimal('10.00')

    # Initialize discount (if any)
    discount = Decimal('0.00')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Create checkout order and populate required fields
            order = Checkout(
                user=request.user,
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                city=form.cleaned_data['city'],
                state=form.cleaned_data['state'],
                zip_code=form.cleaned_data['zip_code'],
                subtotal=total_price,
                delivery_charge=delivery_charge,
                total=total_price + delivery_charge - discount
            )
            order.save()

            # Clear the cart after successful checkout
            cart_items.delete()

            return redirect('index')  # Redirect after order processing
    else:
        form = CheckoutForm()

    total_price_with_delivery = total_price + delivery_charge - discount

    return render(request, 'demoapp/checkout.html', {
        'form': form,
        'total_price': total_price,
        'delivery_charge': delivery_charge,
        'discount': discount,
        'total_price_with_delivery': total_price_with_delivery,
    })
def download_bill(request, order_id):
    try:
        # Fetch the order using order_id
        order = Orders.objects.get(oid=order_id)

        # Include products in the context if available, assuming `order.products` returns product items
        products = order.products.all() if hasattr(order, 'products') else []

        # Prepare context for PDF generation
        context = {
            'order': order,
            'products': products,  # List of product items if available
            'total_price': order.price,  # Use the price from the order
            'delivery_charge': 0,
            'discount': 0,
            'total_price_with_delivery': order.price  # Adjust as needed for delivery
        }

        # Render HTML to string
        template_path = 'demoapp/bill.html'
        template = get_template(template_path)
        html = template.render(context)

        # Generate PDF response
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="order_{order_id}_bill.pdf"'

        # Convert HTML to PDF
        pisa_status = pisa.CreatePDF(html, dest=response)

        # Check for PDF generation errors
        if pisa_status.err:
            return HttpResponse('We had some errors <pre>' + html + '</pre>')

        return response

    except Orders.DoesNotExist:
        return HttpResponse('No order matches the given query.')

    try:
        # Fetch the order using order_id
        order = Orders.objects.get(oid=order_id)

        # Prepare context for PDF generation
        context = {
            'order': order,
            'total_price': order.price,  # Use the price from the order
            'delivery_charge': 0,
            'discount': 0,
            'total_price_with_delivery': order.price  # Adjust as needed for delivery
        }

        # Render HTML to string
        template_path = 'demoapp/bill.html'
        template = get_template(template_path)
        html = template.render(context)

        # Generate PDF response
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="order_{order_id}_bill.pdf"'

        # Convert HTML to PDF
        pisa_status = pisa.CreatePDF(html, dest=response)

        # Check for PDF generation errors
        if pisa_status.err:
            return HttpResponse('We had some errors <pre>' + html + '</pre>')

        return response

    except Orders.DoesNotExist:
        return HttpResponse('No order matches the given query.')

    
@login_required
def order_history_view(request):
    # Fetch checkouts for the logged-in user
    checkouts = Checkout.objects.filter(user=request.user)

    # Check if any orders exist
    if not checkouts.exists():
        messages.info(request, "You have no order history.")

    return render(request, 'demoapp/history.html', {'checkouts': checkouts})
