from django import forms
from .models import Order

class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'email', 'address', 'postal_code', 'city']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Введите имя'})
        self.fields['last_name'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Введите фамилию'})
        self.fields['email'].widget.attrs.update({'class': 'form-input', 'placeholder': 'example@mail.com'})
        self.fields['address'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Улица, дом, квартира'})
        self.fields['postal_code'].widget.attrs.update({'class': 'form-input', 'placeholder': '123456'})
        self.fields['city'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Город'})