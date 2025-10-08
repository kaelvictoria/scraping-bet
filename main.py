import requests

# Example dynamic input values
cust_id = "58"
hotel_id = "26114"
check_in = "2025-08-10"
check_out = "2025-08-12"

# Base URL (pattern taken from your example)
url = f"https://secure.reservit.com/fo/booking/{cust_id}/{hotel_id}/dates"

# Params captured from browser network tab (you can add more if needed)
params = {
    "specialMode": "default",
    "langcode": "EN",
    "partid": "0",
    "custid": cust_id,
    "hotelid": hotel_id,
    "m": "bookingReservit",
    "CheckInDate": check_in,
    "CheckOutDate": check_out
}

# Add headers to mimic a real browser
headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
}

# Make the request
response = requests.get(url, params=params, headers=headers)

# Output basic results
print("Status Code:", response.status_code)
print("Response (first 500 chars):\n", response.text[:500])