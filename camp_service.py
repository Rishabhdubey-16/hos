
import json
import os
import uuid
from datetime import datetime

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

# Define the location of the health camps JSON file
CAMPS_PATH = os.path.join(
    os.path.dirname(__file__),
    '..',
    'static',
    'data',
    'camps.json'
)


# --------------------------------------------------
# DATA STORAGE FUNCTIONS
# --------------------------------------------------

def _load():
    """Load health camp records from the JSON file."""

    if not os.path.exists(CAMPS_PATH):
        return {"camps": []}

    try:
        with open(CAMPS_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Ensure the required data structure exists
        if "camps" not in data:
            data["camps"] = []

        return data

    except (json.JSONDecodeError, OSError) as error:
        print(f"Error loading camp data: {error}")
        return {"camps": []}


def _save(data):
    """Save updated health camp records into JSON storage."""

    # Create the directory if it does not exist
    os.makedirs(os.path.dirname(CAMPS_PATH), exist_ok=True)

    try:
        with open(CAMPS_PATH, 'w', encoding='utf-8') as f:
            json.dump(
                data,
                f,
                ensure_ascii=False,
                indent=2
            )
    except OSError as error:
        print(f"Error saving camp data: {error}")
        raise


# --------------------------------------------------
# HEALTH CAMP MANAGEMENT
# --------------------------------------------------

def create_camp(village, location, date, time, services,
                asha_name, asha_phone):
    """
    Create a new health camp with basic information.

    Each camp receives a unique ID and an empty
    beneficiary registration list.
    """

    data = _load()

    camp = {
        "id": str(uuid.uuid4())[:8],
        "village": village,
        "location": location,
        "date": date,
        "time": time,
        "services": services,
        "asha_name": asha_name,
        "asha_phone": asha_phone,
        "created_at": datetime.utcnow().isoformat(),
        "beneficiaries": []
    }

    # Add the newly created camp to the records
    data["camps"].append(camp)

    _save(data)

    return camp


def list_camps(village=None):
    """Retrieve all camps or filter them by village."""

    data = _load()
    camps = data["camps"]

    # Apply village-based filtering when requested
    if village:
        camps = [
            c for c in camps
            if village.lower() in c["village"].lower()
        ]

    # Display camps in chronological order
    camps.sort(key=lambda c: c["date"])

    return camps


def get_camp(camp_id):
    """Find and return a camp using its unique ID."""

    data = _load()

    for camp in data["camps"]:
        if camp["id"] == camp_id:
            return camp

    return None


# --------------------------------------------------
# BENEFICIARY REGISTRATION
# --------------------------------------------------

def register_beneficiary(camp_id, name, phone):
    """
    Register a beneficiary for a selected health camp.

    Duplicate registrations are prevented using
    the beneficiary's phone number.
    """

    data = _load()

    for camp in data["camps"]:

        if camp["id"] == camp_id:

            # Check whether the phone number is already registered
            existing = next(
                (
                    b for b in camp["beneficiaries"]
                    if b["phone"] == phone
                ),
                None
            )

            if existing:
                return camp, existing

            # Create a new beneficiary record
            beneficiary = {
                "id": str(uuid.uuid4())[:8],
                "name": name,
                "phone": phone,
                "registered_at": datetime.utcnow().isoformat(),
                "checked_in": False,
                "checked_in_at": None
            }

            camp["beneficiaries"].append(beneficiary)

            _save(data)

            return camp, beneficiary

    return None, None


# --------------------------------------------------
# ATTENDANCE MANAGEMENT
# --------------------------------------------------

def check_in_beneficiary(camp_id, beneficiary_id):
    """Mark a registered beneficiary as attended."""

    data = _load()

    for camp in data["camps"]:

        if camp["id"] == camp_id:

            for beneficiary in camp["beneficiaries"]:

                if beneficiary["id"] == beneficiary_id:

                    # Update attendance status and timestamp
                    beneficiary["checked_in"] = True
                    beneficiary["checked_in_at"] = (
                        datetime.utcnow().isoformat()
                    )

                    _save(data)

                    return beneficiary

    return None


# --------------------------------------------------
# ATTENDANCE REPORTING
# --------------------------------------------------

def get_missed_beneficiaries(camp_id):
    """Return beneficiaries who have not checked in."""

    camp = get_camp(camp_id)

    if not camp:
        return []

    missed = [
        b for b in camp["beneficiaries"]
        if not b["checked_in"]
    ]

    return missed


def get_attended_beneficiaries(camp_id):
    """Return beneficiaries who successfully checked in."""

    camp = get_camp(camp_id)

    if not camp:
        return []

    attended = [
        b for b in camp["beneficiaries"]
        if b["checked_in"]
    ]

    return attended


# --------------------------------------------------
# ADDITIONAL CAMP UTILITY FUNCTIONS
# --------------------------------------------------

def get_total_camps():
    """Return the total number of registered health camps."""

    data = _load()
    return len(data["camps"])


def get_total_beneficiaries(camp_id):
    """Calculate the total registered beneficiaries."""

    camp = get_camp(camp_id)

    if not camp:
        return 0

    return len(camp["beneficiaries"])


def get_attendance_summary(camp_id):
    """Generate a summary of camp attendance."""

    camp = get_camp(camp_id)

    if not camp:
        return None

    total = len(camp["beneficiaries"])

    attended = sum(
        1 for b in camp["beneficiaries"]
        if b["checked_in"]
    )

    missed = total - attended

    attendance_percentage = (
        (attended / total) * 100 if total > 0 else 0
    )

    return {
        "camp_id": camp_id,
        "village": camp["village"],
        "total_beneficiaries": total,
        "attended": attended,
        "missed": missed,
        "attendance_percentage": round(
            attendance_percentage, 2
        )
    }


def search_beneficiary(camp_id, search_term):
    """Search beneficiaries using their name or phone number."""

    camp = get_camp(camp_id)

    if not camp:
        return []

    search_term = str(search_term).lower().strip()

    results = []

    for beneficiary in camp["beneficiaries"]:

        name_match = (
            search_term in beneficiary["name"].lower()
        )

        phone_match = (
            search_term in beneficiary["phone"]
        )

        if name_match or phone_match:
            results.append(beneficiary)

    return results


def get_camps_by_date(target_date):
    """Find health camps scheduled on a particular date."""

    camps = list_camps()

    matching_camps = [
        camp for camp in camps
        if camp["date"] == target_date
    ]

    return matching_camps


def get_camps_by_asha(asha_name):
    """Retrieve camps managed by a particular ASHA worker."""

    data = _load()

    matching_camps = [
        camp for camp in data["camps"]
        if asha_name.lower() in camp["asha_name"].lower()
    ]

    return matching_camps


def delete_camp(camp_id):
    """Delete a camp using its unique identifier."""

    data = _load()

    original_count = len(data["camps"])

    data["camps"] = [
        camp for camp in data["camps"]
        if camp["id"] != camp_id
    ]

    # Check whether a camp was actually removed
    if len(data["camps"]) == original_count:
        return False

    _save(data)

    return True


def get_camp_statistics():
    """Generate overall statistics for all health camps."""

    data = _load()
    camps = data["camps"]

    total_camps = len(camps)

    total_beneficiaries = sum(
        len(camp["beneficiaries"])
        for camp in camps
    )

    total_attended = sum(
        1
        for camp in camps
        for beneficiary in camp["beneficiaries"]
        if beneficiary["checked_in"]
    )

    total_missed = total_beneficiaries - total_attended

    return {
        "total_camps": total_camps,
        "total_beneficiaries": total_beneficiaries,
        "total_attended": total_attended,
        "total_missed": total_missed,
        "overall_attendance": round(
            (total_attended / total_beneficiaries) * 100,
            2
        ) if total_beneficiaries else 0
    }
print(neeraj)

   total_attended = sum(
        1
        for camp in camps
        for beneficiary in camp["beneficiaries"]
        if beneficiary["checked_in"]
    )
