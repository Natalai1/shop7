from django.urls import reverse
from django.templatetags.static import static
from .models import Category

EXTERNAL_CATEGORY_ICONS = {
    'noutbuki': 'https://example.com/icons/laptop.svg',
    'office': 'https://example.com/icons/office.svg',
    'electronics': 'https://example.com/icons/electronics.svg',
    'smartphones': 'https://example.com/icons/smartphone.svg',
}

def categories(request):
    cats = Category.objects.all()
    category_menu = []

    for c in cats:
        icon = EXTERNAL_CATEGORY_ICONS.get(c.slug) or static(f'img/categories/{c.slug}.svg')

        category_menu.append({
            'name': c.name,
            'slug': c.slug,
            'url': c.get_absolute_url(),
            'icon': icon,
        })

    POPULAR_SLUGS = ['noutbuki', 'office', 'electronics']

    popular_categories = [
        c for c in category_menu
        if c['slug'] in POPULAR_SLUGS
    ]

    return {
        'categories': cats,
        'category_icons': EXTERNAL_CATEGORY_ICONS,
        'category_menu': category_menu,
        'popular_categories': popular_categories,
    }