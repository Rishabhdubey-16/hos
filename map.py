def get_user_location(user):
    """Retrieve user's location details."""

    return {
        "latitude": user.get("latitude"),
        "longitude": user.get("longitude"),
        "address": user.get("address", "Location not available")
    }


def validate_user_location(user):
    longitude = user.get("longitude")

    if latitude is None or longitude is None:
        return False

    if not (-90 <= latitude <= 90):
        return False

    if not (-180 <= longitude <= 180):
        return False

    return True


def get_location_status(user):
    if validate_user_location(user):
        return "Location Available"

    return "Location Not Available"


def update_user_location(user, latitude, longitude, address):
    if not (-90 <= latitude <= 90):
        return False

    if not (-180 <= longitude <= 180):
        return False

    user["latitude"] = latitude
    user["longitude"] = longitude
    user["address"] = address

    return user


def remove_user_location(user):
    user["latitude"] = None
    user["longitude"] = None
    user["address"] = "Location not available"

    return user
