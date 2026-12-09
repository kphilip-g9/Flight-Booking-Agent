import json
from pathlib import Path
from datetime import datetime
from tools.registry import tool

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "flights.json"

def _load_flights():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)

@tool(
    name="search_flights",
    description=(
        "Search the mock flight database. Use this when the user wants flights. "
        "Provide source, destination and date. Optional filters include max_price, "
        "arrival_before, departure_after, and cabin_class. Only flights with seats "
        "available are returned."
    ),
    parameters={
        "type": "object",
        "properties": {
            "source": {"type": "string", "description": "Departure city"},
            "destination": {"type": "string", "description": "Arrival city"},
            "date": {"type": "string", "description": "Travel date YYYY-MM-DD"},
            "max_price": {"type": ["number", "null"], "description": "Maximum one-way price in INR"},
            "arrival_before": {"type": ["string", "null"], "description": "Latest arrival time HH:MM"},
            "departure_after": {"type": ["string", "null"], "description": "Earliest departure time HH:MM"},
            "cabin_class": {"type": ["string", "null"], "description": "Economy or Business"},
        },
        "required": ["source", "destination", "date"],
        "additionalProperties": False,
    },
)
def search_flights(
    source: str,
    destination: str,
    date: str,
    max_price=None,
    arrival_before=None,
    departure_after=None,
    cabin_class=None,
):
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {"error": "Date must use YYYY-MM-DD format."}

    flights = _load_flights()
    results = []

    for flight in flights:
        if flight["source"].casefold() != source.strip().casefold():
            continue
        if flight["destination"].casefold() != destination.strip().casefold():
            continue
        if flight["date"] != date:
            continue
        if flight["available_seats"] <= 0:
            continue
        if max_price is not None and flight["price"] > float(max_price):
            continue
        if arrival_before and flight["arrival_time"] > arrival_before:
            continue
        if departure_after and flight["departure_time"] < departure_after:
            continue
        if cabin_class and flight["cabin_class"].casefold() != cabin_class.casefold():
            continue
        results.append(flight)

    results.sort(key=lambda item: item["price"])
    return {"count": len(results), "flights": results}

@tool(
    name="get_flight_details",
    description="Get full details of a flight using its flight_id.",
    parameters={
        "type": "object",
        "properties": {
            "flight_id": {"type": "string", "description": "Flight ID, e.g. FL101"}
        },
        "required": ["flight_id"],
        "additionalProperties": False,
    },
)
def get_flight_details(flight_id: str):
    for flight in _load_flights():
        if flight["flight_id"].casefold() == flight_id.casefold():
            return flight
    return {"error": f"No flight found with ID {flight_id}."}

@tool(
    name="check_availability",
    description="Check the currently recorded seat availability for a flight.",
    parameters={
        "type": "object",
        "properties": {
            "flight_id": {"type": "string", "description": "Flight ID"}
        },
        "required": ["flight_id"],
        "additionalProperties": False,
    },
)
def check_availability(flight_id: str):
    for flight in _load_flights():
        if flight["flight_id"].casefold() == flight_id.casefold():
            return {
                "flight_id": flight_id,
                "available": flight["available_seats"] > 0,
                "available_seats": flight["available_seats"],
            }
    return {"error": f"No flight found with ID {flight_id}."}
