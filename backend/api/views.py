"""
API views for flight optimizer.
"""
import sys
import os

# Add parent directory to path to import flight_optimizer module
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

# Import flight optimizer functions
import importlib.util
spec = importlib.util.spec_from_file_location("flight_optimizer", os.path.join(project_root, "flight_optimizer.py"))
flight_optimizer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flight_optimizer)
find_best_flight = flight_optimizer.find_best_flight


@api_view(['POST'])
def search_flights(request):
    """
    API endpoint to search for the best flight per kilometer.
    Expects JSON: {"from_city": "London", "to_cities": ["Paris", "Berlin"]}
    """
    from_city = request.data.get('from_city')
    to_cities = request.data.get('to_cities', [])
    
    if not from_city:
        return Response(
            {'error': 'from_city is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if not to_cities or not isinstance(to_cities, list):
        return Response(
            {'error': 'to_cities must be a non-empty list'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        result = find_best_flight(from_city, to_cities)
        
        if result:
            destination, price_per_km, total_price = result
            return Response({
                'destination': destination,
                'price_per_km': round(price_per_km, 2),
                'total_price': round(total_price, 2)
            })
        else:
            return Response(
                {'error': 'No flights found for the given cities'},
                status=status.HTTP_404_NOT_FOUND
            )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
