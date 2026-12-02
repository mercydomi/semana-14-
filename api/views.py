from django.db import DatabaseError, connection
from django.http import JsonResponse
from rest_framework.viewsets import ModelViewSet

from .models import Product
from .serializers import ProductSerializer


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


def health(request):
    if connection.vendor != 'postgresql':
        return JsonResponse({'status': 'unhealthy'}, status=503)
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse({'status': 'unhealthy'}, status=503)
    return JsonResponse({'status': 'healthy'})
