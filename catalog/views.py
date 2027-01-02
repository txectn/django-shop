from rest_framework.views import APIView
from rest_framework.response import Response
# from rest_framework import permissions

from .models import Product
from .serializers import ProductSerializer

class ProductListView(APIView):
    permission_classes = []  # Allow any user to access this view
    serializer_class = ProductSerializer
    
    def get(self, request):
        products = Product.objects.all()
        serializer = self.serializer_class(products, many=True)
        return Response(serializer.data)


