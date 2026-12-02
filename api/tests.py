from unittest.mock import patch

from django.db import OperationalError, connection
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from .models import Product


class ProductAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.product = Product.objects.create(
            name='Teclado mecánico', price='199.90', stock=12, category='Periféricos'
        )

    def test_list_products(self):
        response = self.client.get('/api/products/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], self.product.name)

    def test_create_update_and_delete_product(self):
        create_response = self.client.post(
            '/api/products/',
            {'name': 'Mouse inalámbrico', 'price': '89.50', 'stock': 20, 'category': 'Periféricos'},
            format='json',
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        product_id = create_response.data['id']
        update_response = self.client.patch(
            f'/api/products/{product_id}/', {'stock': 15}, format='json'
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data['stock'], 15)

        delete_response = self.client.delete(f'/api/products/{product_id}/')
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(pk=product_id).exists())


class HealthTests(TestCase):
    def test_health_reflects_database_backend(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200 if connection.vendor == 'postgresql' else 503)

    def test_database_error_returns_503(self):
        with patch.object(connection, 'vendor', 'postgresql'), patch.object(
            connection, 'cursor', side_effect=OperationalError('unavailable')
        ):
            response = self.client.get('/health/')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {'status': 'unhealthy'})
