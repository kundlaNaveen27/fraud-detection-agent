# data.py
from datetime import datetime

CUSTOMER_HISTORY = {
    "CUST001": {
        "name": "John Smith",
        "avg_transaction": 500,
        "max_transaction": 2000,
        "usual_locations": ["New York", "New Jersey"],
        "usual_hours": "9AM-6PM",
        "account_age_years": 5,
        "previous_flags": 0
    },
    "CUST002": {
        "name": "Sarah Johnson",
        "avg_transaction": 1500,
        "max_transaction": 10000,
        "usual_locations": ["California", "Nevada"],
        "usual_hours": "8AM-8PM",
        "account_age_years": 8,
        "previous_flags": 1
    },
    "CUST003": {
        "name": "Mike Davis",
        "avg_transaction": 200,
        "max_transaction": 500,
        "usual_locations": ["Texas"],
        "usual_hours": "10AM-5PM",
        "account_age_years": 2,
        "previous_flags": 0
    }
}

SAMPLE_TRANSACTIONS = [
    {
        "id": "TXN001",
        "customer_id": "CUST001",
        "amount": 15000,
        "type": "wire_transfer",
        "recipient": "Unknown LLC",
        "recipient_country": "Nigeria",
        "time": "02:30 AM",
        "day": "Tuesday",
        "location": "New York",
        "description": "Wire transfer to foreign account"
    },
    {
        "id": "TXN002",
        "customer_id": "CUST002",
        "amount": 800,
        "type": "purchase",
        "recipient": "Amazon",
        "recipient_country": "USA",
        "time": "2:30 PM",
        "day": "Monday",
        "location": "California",
        "description": "Online purchase"
    },
    {
        "id": "TXN003",
        "customer_id": "CUST003",
        "amount": 5000,
        "type": "atm_withdrawal",
        "recipient": "ATM",
        "recipient_country": "USA",
        "time": "11:45 PM",
        "day": "Saturday",
        "location": "Las Vegas",
        "description": "Large ATM withdrawal"
    },
    {
        "id": "TXN004",
        "customer_id": "CUST001",
        "amount": 350,
        "type": "purchase",
        "recipient": "Whole Foods",
        "recipient_country": "USA",
        "time": "5:30 PM",
        "day": "Wednesday",
        "location": "New York",
        "description": "Grocery purchase"
    },
    {
        "id": "TXN005",
        "customer_id": "CUST002",
        "amount": 25000,
        "type": "wire_transfer",
        "recipient": "Crypto Exchange XYZ",
        "recipient_country": "Cayman Islands",
        "time": "3:15 AM",
        "day": "Sunday",
        "location": "Unknown",
        "description": "Crypto transfer"
    }
]


def get_transaction(txn_id):
    """Get transaction by ID"""
    for txn in SAMPLE_TRANSACTIONS:
        if txn["id"] == txn_id:
            return txn
    return None


def get_customer(customer_id):
    """Get customer history"""
    return CUSTOMER_HISTORY.get(customer_id, {})