location file for user
def get_user_location(user):
    """Retrieve user's location details."""
    return {
        "latitude": user.get("latitude"),
        "longitude": user.get("longitude"),
        "address": user.get("address", "Location not available")
    }
