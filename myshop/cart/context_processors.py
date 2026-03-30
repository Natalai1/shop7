from .cart import Cart
from shop.models import Category


def cart(request):
    """Return the cart object for templates."""
    return {'cart': Cart(request)}


def categories(request):
    """Provide product categories to templates."""
    return {'categories': Category.objects.all()}
