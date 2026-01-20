#!/usr/bin/env python3
"""
Flight Optimizer - Finds the cheapest flight per kilometer
"""

import argparse
import sys
import requests
import math
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple


API_KEY = "fUfVhV-v87mtISxkJPlasopiB3mmosJ1"
BASE_URL = "https://tequila-api.kiwi.com"


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth using Haversine formula.
    Returns distance in kilometers.
    """
    # Earth radius in kilometers
    R = 6371.0
    
    # Convert to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance


def get_airport_code(city_name: str) -> Optional[Dict]:
    """
    Look up airport code for a city using Kiwi Locations API.
    Returns airport information including code and coordinates.
    """
    headers = {
        "apikey": API_KEY,
        "Content-Type": "application/json"
    }
    
    params = {
        "term": city_name,
        "location_types": "airport",
        "limit": 1,
        "active_only": "true"
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/locations/query",
            headers=headers,
            params=params
        )
        response.raise_for_status()
        
        data = response.json()
        if data.get("locations") and len(data["locations"]) > 0:
            location = data["locations"][0]
            # Check if it's an airport type
            if location.get("type") == "airport":
                return {
                    "code": location.get("code"),
                    "id": location.get("id"),
                    "lat": float(location.get("location", {}).get("lat", 0)),
                    "lon": float(location.get("location", {}).get("lon", 0))
                }
        
        # If no airport found, try searching for city and get main airport
        params["location_types"] = "city"
        response = requests.get(
            f"{BASE_URL}/locations/query",
            headers=headers,
            params=params
        )
        response.raise_for_status()
        
        data = response.json()
        if data.get("locations") and len(data["locations"]) > 0:
            city = data["locations"][0]
            # Try to get airport from city
            city_code = city.get("code")
            if city_code:
                # Search for airports in this city
                params = {
                    "term": city_code,
                    "location_types": "airport",
                    "limit": 1,
                    "active_only": "true"
                }
                response = requests.get(
                    f"{BASE_URL}/locations/query",
                    headers=headers,
                    params=params
                )
                response.raise_for_status()
                data = response.json()
                if data.get("locations") and len(data["locations"]) > 0:
                    location = data["locations"][0]
                    if location.get("type") == "airport":
                        return {
                            "code": location.get("code"),
                            "id": location.get("id"),
                            "lat": float(location.get("location", {}).get("lat", 0)),
                            "lon": float(location.get("location", {}).get("lon", 0))
                        }
        
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error looking up airport for {city_name}: {e}", file=sys.stderr)
        return None


def search_flights(fly_from: str, fly_to: str) -> Optional[Dict]:
    """
    Search for flights between two airports using Kiwi Search API.
    Returns the cheapest flight information.
    """
    headers = {
        "apikey": API_KEY,
        "Content-Type": "application/json"
    }
    
    # Calculate dates for next 24 hours
    date_from = datetime.now()
    date_to = date_from + timedelta(days=1)
    
    params = {
        "fly_from": fly_from,
        "fly_to": fly_to,
        "date_from": date_from.strftime("%d/%m/%Y"),
        "date_to": date_to.strftime("%d/%m/%Y"),
        "adults": 1,
        "flight_type": "oneway",
        "limit": 1,
        "sort": "price",
        "asc": 1,
        "curr": "USD"
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/v2/search",
            headers=headers,
            params=params
        )
        response.raise_for_status()
        
        data = response.json()
        if data.get("data") and len(data["data"]) > 0:
            return data["data"][0]
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error searching flights from {fly_from} to {fly_to}: {e}", file=sys.stderr)
        return None


def find_best_flight(from_city: str, to_cities: List[str]) -> Optional[Tuple[str, float, float]]:
    """
    Find the best flight (cheapest per kilometer) from a departure city to a list of destination cities.
    Returns tuple of (destination_city, price_per_km, total_price) or None if no flights found.
    """
    # Get departure airport
    from_airport = get_airport_code(from_city)
    if not from_airport:
        print(f"Error: Could not find airport for departure city: {from_city}", file=sys.stderr)
        return None
    
    best_destination = None
    best_price_per_km = float('inf')
    best_total_price = 0.0
    
    # Check each destination city
    for to_city in to_cities:
        to_airport = get_airport_code(to_city)
        if not to_airport:
            print(f"Warning: Could not find airport for destination city: {to_city}", file=sys.stderr)
            continue
        
        # Search for flights
        flight = search_flights(from_airport["code"], to_airport["code"])
        if not flight:
            print(f"Warning: No flights found from {from_city} to {to_city}", file=sys.stderr)
            continue
        
        # Get flight price
        price = flight.get("price", 0)
        if price == 0:
            continue
        
        # Calculate distance
        distance = haversine_distance(
            from_airport["lat"], from_airport["lon"],
            to_airport["lat"], to_airport["lon"]
        )
        
        if distance == 0:
            # If Haversine gives 0, try using distance from API response
            distance = flight.get("distance", 0)
            if distance == 0:
                print(f"Warning: Could not calculate distance for {to_city}", file=sys.stderr)
                continue
        
        # Calculate price per kilometer
        price_per_km = price / distance
        
        # Update best if this is better
        if price_per_km < best_price_per_km:
            best_price_per_km = price_per_km
            best_destination = to_city
            best_total_price = price
    
    if best_destination:
        return (best_destination, best_price_per_km, best_total_price)
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Find the cheapest flight per kilometer between cities"
    )
    parser.add_argument(
        "--from",
        dest="from_city",
        required=True,
        help="Departure city name"
    )
    parser.add_argument(
        "--to",
        dest="to_cities",
        nargs="+",
        required=True,
        help="One or more destination city names"
    )
    
    args = parser.parse_args()
    
    result = find_best_flight(args.from_city, args.to_cities)
    
    if result:
        destination, price_per_km, total_price = result
        print(f"{destination}")
        print(f"${price_per_km:.2f}/km")
    else:
        print("No flights found for the given cities.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
