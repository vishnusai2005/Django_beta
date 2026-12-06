from django.shortcuts import render, HttpResponse 
from .models import Product
from .forms import ProductForm 
# Create your views here.
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data 
            Product.objects.create(
                title = data['title'],
                brand = data['brand'],
                price = data['price'],
                imageUrl = data['imageUrl'],
                rating = data['rating'],
               
            )
            return HttpResponse("Product added successfully!")

    form = ProductForm()
    return render(request, 'products/add_product.html', {'form': form})
    