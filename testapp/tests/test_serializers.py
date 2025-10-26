from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
    def test_serializer_valid_data(self):
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'add'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        
    def test_serializer_invalid_operation(self):
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'invalid'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)

    def test_serializer_missing_num1(self):
        data = {'num2': 5.2, 'operation': 'add'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_serializer_divide_by_zero(self):
         data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
         serializer = CalculationSerializer(data=data)
         self.assertFalse(serializer.is_valid())
         self.assertIn('non_field_errors', serializer.errors)

    def test_serializer_valid_data_create(self):
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'add'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 5.2)
        self.assertEqual(calculation.operation, 'add')
        self.assertIsNotNone(calculation.result)