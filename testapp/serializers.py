from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'num1', 'num2', 'operation', 'result']

    def validate_operation(self, value):
        valid_operations = ['add', 'subtract', 'multiply', 'divide']
        if value not in valid_operations:
            raise serializers.ValidationError("Invalid operation. Must be add, subtract, multiply, or divide.")
        return value

    def validate(self, data):
        """
        Check that num1 and num2 are provided.
        """
        if not ('num1' in data and 'num2' in data):
            raise serializers.ValidationError("Both num1 and num2 are required.")

        if data['operation'] == 'divide' and data['num2'] == 0:
            raise serializers.ValidationError("Cannot divide by zero.")

        return data