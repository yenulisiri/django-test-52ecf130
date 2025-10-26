from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_get_endpoint(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_endpoint_detail(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.0)

    def test_get_endpoint_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
    def test_post_endpoint_add(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15.0)
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_subtract(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_multiply(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 50.0)
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_divide(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 2.0)
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_invalid_operation(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'invalid'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('operation', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_invalid_data(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_put_endpoint(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        data = {'num1': 20.0, 'num2': 10.0, 'operation': 'subtract'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        calculation.refresh_from_db()
        self.assertEqual(calculation.result, 10.0)

    def test_put_endpoint_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        data = {'num1': 20.0, 'num2': 10.0, 'operation': 'subtract'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_endpoint(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add', result=15.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_endpoint_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_add_positive_numbers(self):
        url = reverse('calculation-list')
        data = {'num1': 123.45, 'num2': 67.89, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 191.34)

    def test_add_negative_and_zero(self):
        url = reverse('calculation-list')
        data = {'num1': -50.0, 'num2': 0.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -50.0)

    def test_reject_non_numeric_input(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 10.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_reject_missing_operand(self):
        url = reverse('calculation-list')
        data = {'num1': 15.5, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_subtract_positive_numbers(self):
        url = reverse('calculation-list')
        data = {'num1': 10.5, 'num2': 3.2, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.3)

    def test_subtract_negative_results(self):
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'num2': 12.5, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -7.5)

    def test_subtract_with_zero(self):
        url = reverse('calculation-list')
        data = {'num1': 8.7, 'num2': 0.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 8.7)

    def test_reject_non_numeric_subtract(self):
        url = reverse('calculation-list')
        data = {'num1': 'invalid_string', 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_reject_missing_operand_subtract(self):
        url = reverse('calculation-list')
        data = {'num1': 7.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_multiply_positive_numbers(self):
        url = reverse('calculation-list')
        data = {'num1': 5.5, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 11.0)

    def test_multiply_negative_and_zero(self):
        url = reverse('calculation-list')
        data = {'num1': -3.0, 'num2': 4.5, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -13.5)

        data = {'num1': 7.8, 'num2': 0.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_reject_non_numeric_multiply(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 10.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_reject_missing_operand_multiply(self):
        url = reverse('calculation-list')
        data = {'num1': 15.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_divide_positive_numbers(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_divide_negative_and_zero_numerator(self):
        url = reverse('calculation-list')
        data = {'num1': -7.5, 'num2': 2.5, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -3.0)

        data = {'num1': 0.0, 'num2': 5.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_reject_divide_by_zero(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_reject_non_numeric_divide(self):
        url = reverse('calculation-list')
        data = {'num1': 'invalid_number', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        data = {'num1': 10.0, 'num2': 'another_invalid', 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)