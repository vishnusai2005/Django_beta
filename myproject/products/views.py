from django.shortcuts import render, HttpResponse 
from .models import Product

# Create your views here.
def add_product(request):
    if request.method == "POST":
            title = request.POST.get('title')
            brand = request.POST.get('brand')
            price = request.POST.get('price')
            imageUrl = request.POST.get('imageUrl')
            rating = request.POST.get('rating')
            if not title  or not brand or not price or not imageUrl or not rating:
                 return HttpResponse("Please fill in all the fields.")
            Product.objects.create(
                  title = title,
                  brand = brand,
                  price = price,
                  imageUrl = imageUrl,
                  rating = rating
            )
            return HttpResponse("Product added successfully!")
    return render(request, 'products/add_product.html')