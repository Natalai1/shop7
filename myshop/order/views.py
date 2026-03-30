from django.shortcuts import render, redirect
from django.urls import reverse
from .models import OrderItem
from .form import OrderCreateForm
from cart.cart import Cart

def order_create(request):
    cart = Cart(request)
    
    if request.method == 'POST':
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save()  # Сохраняем заказ с данными из формы
            
            # Создаем элементы заказа из корзины
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    price=item['price'],
                    quantity=item['quantity']
                )
            
            # Очищаем корзину
            cart.clear()
            
            # Перенаправляем на страницу успеха
            return render(request, 'orders/order/created.html', {'order': order})
    else:
        form = OrderCreateForm()
    
    return render(request, 'orders/order/create.html', {
        'cart': cart,
        'form': form
    })