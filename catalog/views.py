from rest_framework.views import APIView
from rest_framework.response import Response
# from rest_framework import permissions

class ProductListView(APIView):
    permission_classes = []  # Allow any user to access this view

    def get(self, request):
        return Response({
            "success": True,
            "message": "Products retrieved successfully.",
            "data": [],
        })