from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework import permissions

class CalculationAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = serializer.validated_data['operation']

            if operation == 'add':
                result = num1 + num2
            elif operation == 'subtract':
                result = num1 - num2
            elif operation == 'multiply':
                result = num1 * num2
            elif operation == 'divide':
                result = num1 / num2
            else:
                return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

            serializer.save(result=result)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, pk=None):
        if pk:
            try:
                calculation = Calculation.objects.get(pk=pk)
                serializer = CalculationSerializer(calculation)
                return Response(serializer.data)
            except Calculation.DoesNotExist:
                return Response(status=status.HTTP_404_NOT_FOUND)
        else:
            calculations = Calculation.objects.all()
            serializer = CalculationSerializer(calculations, many=True)
            return Response(serializer.data)

    def put(self, request, pk):
         try:
            calculation = Calculation.objects.get(pk=pk)
         except Calculation.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

         serializer = CalculationSerializer(calculation, data=request.data)
         if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = serializer.validated_data['operation']

            if operation == 'add':
                result = num1 + num2
            elif operation == 'subtract':
                result = num1 - num2
            elif operation == 'multiply':
                result = num1 * num2
            elif operation == 'divide':
                result = num1 / num2
            else:
                return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

            serializer.save(result=result)
            return Response(serializer.data, status=status.HTTP_200_OK)
         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            calculation = Calculation.objects.get(pk=pk)
            calculation.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Calculation.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)