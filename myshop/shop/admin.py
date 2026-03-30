from django.contrib import admin
from .models import Category, Product

class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'price', 'description', 'available', 'created', 'update']
    list_filter = ['available','created', 'update', 'is_popular']
    list_editable = ['price', 'available']
    prepopulated_fields = {'slug':('name',)}

admin.site.register(Product, ProductAdmin)

class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug':('name',)}

admin.site.register(Category, CategoryAdmin)