from django.shortcuts import render, get_object_or_404
from .models import Product, Category
from django.core.paginator import Paginator
from django.db.models import Q
from cart.form import CartAddProductForm

def product_list(request, category_slug=None):
    """Главная страница (популярные товары) и страницы категорий"""
    category = None
    all_categories = Category.objects.all()

    # Если есть category_slug - показываем категорию
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(
            available=True,
            category=category
        ).order_by('name')
        
        # Поиск в категории
        query = request.GET.get('q', '').strip()
        if query:
            products = products.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query)
            )
        
        return render(request, 'shop/product/list.html', {
            'category': category,
            'products': products,
            'query': query if query else None,
            'categories': all_categories,
        })
    
    # Главная страница - показываем популярные товары
    products = Product.objects.filter(
        available=True, 
        is_popular=True
    ).order_by('name')[:8]  # Показываем 8 популярных товаров
    
    return render(request, 'shop/product/list.html', {
        'category': None,
        'products': products,
        'categories': all_categories,
    })


def catalog(request):
    """Страница каталога - все товары с сортировкой и пагинацией"""
    all_categories = Category.objects.all()
    
    # Получаем все доступные товары
    products = Product.objects.filter(available=True)
    
    # Поиск
    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )
    
    # Сортировка
    sort = request.GET.get('sort')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'name_asc':
        products = products.order_by('name')
    elif sort == 'name_desc':
        products = products.order_by('-name')
    else:
        products = products.order_by('name')
    
    # Пагинация (12 товаров на страницу)
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    products_page = paginator.get_page(page_number)
    
    return render(request, 'shop/product/catalog.html', {
        'products': products_page,
        'query': query,
        'current_sort': sort,
        'categories': all_categories,
    })


def product_detail(request, id, slug):
    product = get_object_or_404(Product,
                                id=id,
                                slug=slug,
                                available=True)
    
    cart_product_form = CartAddProductForm()
    all_categories = Category.objects.all()
    
    return render(request, 'shop/product/detail.html', {
        'product': product,
        'cart_product_form': cart_product_form,
        'categories': all_categories,
    })