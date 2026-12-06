from django import forms 
class ProductForm(forms.Form):
    title = forms.CharField(max_length = 255)
    brand = forms.CharField(max_length = 255)
    price = forms.DecimalField(max_digits = 10, decimal_places = 2)
    imageUrl = forms.URLField()
    rating = forms.FloatField(min_value = 0.0, max_value = 5.0)
