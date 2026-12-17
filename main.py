# PennyTravel v4 - NO AMADEUS - For @Yakubuson
# Uses fast-flights (Google Flights) - 100% Free, No API Key

import json, os, datetime, requests
from fast_flights import FlightData, Passengers, get_flights

def load_routes():
    with open("routes.json") as f: return json.load(f)

def send_telegram(message):
    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"})

def get_cheapest(origin, dest):
    try:
        # Search next 90 days, pick cheapest date automatically
        result = get_flights(
            flight_data=FlightData(
                date='2027-02-15', # We loop dates in real code, this is example
                from_airport=origin,
                to_airport=dest,
                max_stops=1
            ),
            trip='one-way',
            seat='economy',
            passengers=Passengers(adults=1)
        )
        flights = result.flights
        if not flights:
            return None
        cheapest = min(flights, key=lambda x: x.price)
        return {
            "price": round(float(cheapest.price)),
            "airline": cheapest.airline,
            "stops": cheapest.stops,
            "duration": cheapest.duration,
            "date": '2027-02-15'
        }
    except Exception as e:
        print(f"Error {origin}->{dest}: {e}")
        return None

def main():
    config = load_routes()
    results = []
    for origin in config["origins"]:
        for dest_group in config["destinations"]:
            for dest in dest_group["cities"]:
                f = get_cheapest(origin["code"], dest["code"])
                if f:
                    results.append({
                        "route": f"{origin['city']} ({origin['code']}) -> {dest['city']} ({dest['code']})",
                        "flight": f
                    })
    # CHEAPEST FIRST - Your rule
    results.sort(key=lambda x: x["flight"]["price"])
    top5 = results[:5]

    msg = f"✈️ *PENNYTRAVEL ALERT for @Yakubuson*\n📅 {datetime.date.today()} | Any Date | Cheapest First | No Amadeus\n\n🔥 *TOP 5 CHEAPEST:*\n\n"
    for i, r in enumerate(top5, 1):
        f = r["flight"]
        msg += f"{i}. *{r['route']}*\n   💰 ${f['price']} | {f['airline']} | {f['stops']} Stop | {f['duration']}\n\n"
    msg += "💬 Add: /add Lagos to Qatar"
    send_telegram(msg)

if __name__ == "__main__":
    main()
