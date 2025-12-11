from flask import Flask, request, jsonify
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


@app.route('/describeNeighborhood', methods=['GET'])
def describe_neighborhood():
    address = request.args.get("address")

    if not address:
        return jsonify({"error": "Missing address"}), 400

    try:
        # 1. GEOCODING
        geocode_url = "https://maps.googleapis.com/maps/api/geocode/json"
        geo_params = {"address": address, "key": GOOGLE_API_KEY}
        geo_resp = requests.get(geocode_url, params=geo_params).json()

        if not geo_resp.get("results"):
            return jsonify({"error": "Location not found"}), 404

        location = geo_resp["results"][0]["geometry"]["location"]
        latlng = f"{location['lat']},{location['lng']}"

        # 2. PLACES API
        places_url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        places_params = {"location": latlng, "radius": 800, "key": GOOGLE_API_KEY}
        places_resp = requests.get(places_url, params=places_params).json()

        places = []
        for place in places_resp.get("results", [])[:10]:
            places.append({
                "name": place.get("name"),
                "type": place.get("types", [])[0] if place.get("types") else "unknown",
                "address": place.get("vicinity")
            })

        return jsonify({
            "description": f"Opis okolicy dla {address}",
            "places": places
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)