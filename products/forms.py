
from django import forms
from .models import Product


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = [
            'name',
            'description',
            'price',
            'category',
            'image',
            'stock'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter product name'
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Enter product description'
            }),

            'price': forms.NumberInput(attrs={
                'placeholder': 'Enter product price'
            }),

            'category': forms.TextInput(attrs={
                'placeholder': 'Enter category'
            }),

            'stock': forms.NumberInput(attrs={
                'placeholder': 'Enter stock quantity'
            }),
        }
