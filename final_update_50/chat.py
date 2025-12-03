import csv
import random
import pandas as pd
import os
from markupsafe import Markup

# File paths (use module directory to avoid working-directory issues)
BASE_DIR = os.path.dirname(__file__)
MUSEUM_DATA_FILE = os.path.join(BASE_DIR, "museum_ticket_prices_6_states.csv")
BOOKING_CSV_FILE = os.path.join(BASE_DIR, "museum_bookings.csv")

# Temporary storage for ongoing booking (cleared after saving)
user_booking = {}

# Load museum data, handle missing file gracefully
try:
    museum_data = pd.read_csv(MUSEUM_DATA_FILE)
except Exception as e:
    print(f"Warning: could not load museum data from {MUSEUM_DATA_FILE}: {e}")
    museum_data = pd.DataFrame(columns=["Country", "State", "Museum", "Adult_Price", "Child_Price", "Senior_Price", "Student_Price"])

# Function to write final booking details to CSV
def save_to_csv(data):
    headers = ["Country", "State", "Museum", "Tickets", "Total Price", "UPI Number", "OTP", "Payment Status"]

    try:
        with open(BOOKING_CSV_FILE, "r") as f:
            pass  # File exists
    except FileNotFoundError:
        with open(BOOKING_CSV_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)

    # Append data
    with open(BOOKING_CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(data)

# Function to get ticket price for a selected museum
def get_ticket_prices(museum_name):
    result = museum_data[museum_data["Museum"].str.lower() == museum_name.lower()]

    if not result.empty:
        return {
            "Adult": result.iloc[0]["Adult_Price"],
            "Child": result.iloc[0]["Child_Price"],
            "Senior": result.iloc[0]["Senior_Price"],
            "Student": result.iloc[0]["Student_Price"]
        }
    return None  # Museum not found

# Step-by-step booking function
def get_response(user_input):
    global user_booking

    if user_input.lower() == "book my ticket":
        user_booking = {}  # Start new booking
        return "Which country are you booking for?" 

    elif "country" not in user_booking:
        user_booking["country"] = user_input
        return f"Which state in {user_booking['country']}?"

    elif "state" not in user_booking:
        user_booking["state"] = user_input
        return f"Which museum in {user_booking['state']}?"

    elif "museum" not in user_booking:
        user_booking["museum"] = user_input
        prices = get_ticket_prices(user_input)

        if prices:
            user_booking["prices"] = prices
            # Ask for tickets breakdown (user can type '2 adult and 1 child' or '1 child and 1 senior')
            return "Please enter ticket counts (e.g. '2 adult and 1 child' or '1 child and 1 senior')."
        else:
            return "Sorry, we don't have ticket data for this museum. Please enter another."

    elif "tickets" not in user_booking:
        # Parse combined ticket counts from user_input
        import re
        import json
        text = user_input.lower()
        counts = {
            'adult': 0,
            'child': 0,
            'senior': 0,
            'student': 0
        }
        # match patterns like '2 adult', '1 child', etc.
        for k in counts.keys():
            m = re.search(r"(\d+)\s*" + k, text)
            if m:
                counts[k] = int(m.group(1))

        # if no specific categories found, try to parse a single integer as total tickets (use adult price)
        if sum(counts.values()) == 0:
            m = re.search(r"(\d+)", text)
            if m:
                counts['adult'] = int(m.group(1))
            else:
                return "I couldn't parse ticket counts. Please enter like '2 adult and 1 child'."

        user_booking['tickets_breakdown'] = counts

        # Compute total price and build price breakdown
        prices = user_booking.get('prices', {})
        total_price = 0
        price_breakdown = {}
        
        for ticket_type in ['adult', 'child', 'senior', 'student']:
            quantity = counts[ticket_type]
            if quantity > 0:
                unit_price = prices.get(ticket_type.capitalize(), 0)
                item_total = quantity * unit_price
                total_price += item_total
                price_breakdown[ticket_type] = {
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'total': item_total
                }

        user_booking['total_price'] = total_price
        user_booking['price_breakdown'] = price_breakdown

        # Build a visible summary with price breakdown
        summary_parts = []
        price_details = []
        for ticket_type, details in price_breakdown.items():
            qty = details['quantity']
            unit = details['unit_price']
            total = details['total']
            summary_parts.append(f"{qty} {ticket_type}")
            price_details.append(f"{qty} × {ticket_type.capitalize()} @ ₹{unit} = <strong>₹{total}</strong>")
        
        summary_text = ", ".join(summary_parts)
        price_breakdown_html = "<br>".join(price_details)
        
        # Encode price breakdown as JSON for passing to payment page
        price_breakdown_json = json.dumps({k: [v['quantity'], v['unit_price'], v['total']] for k, v in price_breakdown.items()})
        
        # Check if free booking
        free_text = " (FREE!)" if total_price == 0 else ""
        
        button_html = f"<button class='proceed-pay' data-total='{total_price}' data-summary='{summary_text}' data-breakdown='{price_breakdown_json}'>Proceed to Payment (₹{total_price}{free_text})</button>"
        return Markup(f"<div style='margin: 12px 0;'><strong>Price Breakdown:</strong><br>{price_breakdown_html}<br><br><strong>Total for {summary_text} is ₹{total_price}{free_text}</strong></div><br>{button_html}")

    elif "upi_number" not in user_booking:
        user_booking["upi_number"] = user_input
        user_booking["otp"] = random.randint(100000, 999999)
        return f"Generated OTP: {user_booking['otp']}. Please enter the OTP."

    elif "otp_entered" not in user_booking:
        user_booking["otp_entered"] = user_input

        if user_booking["otp_entered"] == str(user_booking["otp"]):
            user_booking["payment_status"] = "Success"
            response = "Payment successful! Your booking is confirmed."
        else:
            user_booking["payment_status"] = "Failed"
            response = "Incorrect OTP. Payment failed."

        # Save final booking details to CSV
        save_to_csv([
            user_booking["country"],
            user_booking["state"],
            user_booking["museum"],
            f"Adult: {user_booking['adult_tickets']}, Child: {user_booking['child_tickets']}, "
            f"Senior: {user_booking['senior_tickets']}, Student: {user_booking['student_tickets']}",
            user_booking["total_price"],
            user_booking["upi_number"],
            user_booking["otp"],
            user_booking["payment_status"]
        ])

        user_booking = {}  # Reset after saving
        return response

    return "I didn't understand. Please repeat."
