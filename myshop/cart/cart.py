from decimal import Decimal
from django.conf import settings
from shop.models import Product

class Cart(object):
    def __init__(self, request):
        self.session = request.session
        # sanitize entire session to convert any Decimal values to strings
        changed = False
        for key, value in list(self.session.items()):
            try:
                # Convert direct Decimal values
                if isinstance(value, Decimal):
                    self.session[key] = str(value)
                    changed = True
                # Convert Decimal inside dicts
                elif isinstance(value, dict):
                    new_dict = {}
                    modified = False
                    for k, v in value.items():
                        if isinstance(v, Decimal):
                            new_dict[k] = str(v)
                            modified = True
                        else:
                            new_dict[k] = v
                    if modified:
                        self.session[key] = new_dict
                        changed = True
                # Convert Decimal inside lists/tuples
                elif isinstance(value, (list, tuple)):
                    new_list = []
                    modified = False
                    for v in value:
                        if isinstance(v, Decimal):
                            new_list.append(str(v))
                            modified = True
                        else:
                            new_list.append(v)
                    if modified:
                        # store as list
                        self.session[key] = new_list
                        changed = True
            except Exception:
                # if any unexpected structure, skip
                pass
        if changed:
            self.session.modified = True

        cart = self.session.get(settings.CART_SESSION_ID)
        # sanitize cart data from session to ensure serializability
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        else:
            sanitized = {}
            for pid, item in cart.items():
                # normalize quantity to int
                qty = int(item.get('quantity', 0))
                price = item.get('price')
                try:
                    if isinstance(price, Decimal):
                        price = str(price)
                except Exception:
                    pass
                sanitized[pid] = {'quantity': qty, 'price': str(price)}
            # if sanitized differs, overwrite session
            if sanitized != cart:
                self.session[settings.CART_SESSION_ID] = sanitized
                self.session.modified = True
                cart = sanitized
        self.cart = cart

    def add(self, product, quantity=1, update_quantity=False):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0,
                                      'price': str(product.price)}
        if update_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity
        self.save()

    def save(self):
        # Ensure all values stored in session are JSON-serializable
        safe_cart = {}
        for pid, item in self.cart.items():
            # quantity should be int, price stored as string
            qty = int(item.get('quantity', 0))
            price = item.get('price')
            # if price is Decimal, convert to string
            try:
                from decimal import Decimal
                if isinstance(price, Decimal):
                    price = str(price)
            except Exception:
                pass
            safe_cart[pid] = {
                'quantity': qty,
                'price': str(price)
            }
        self.session[settings.CART_SESSION_ID] = safe_cart
        self.session.modified = True

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save() 

    def clear(self):
        del self.session[settings.CART_SESSION_ID]
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        
        # create a shallow copy of the outer dict and copies of inner item dicts
        cart = {pid: item.copy() for pid, item in self.cart.items()}
        
        for product in products:
            pid = str(product.id)
            if pid in cart:
                cart[pid]['product'] = product
        
        for item in cart.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())