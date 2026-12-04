"""Run against the local demo with Python 3 after starting LabTrack."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from uuid import uuid4
import urllib.error

from verify_api import Client, EQUIPMENT


def reserve(client, payload):
    # Capture the actual status for concurrent requests, whose order varies.
    import json
    import urllib.request
    headers = dict(client.headers, **{"Content-Type": "application/json"})
    from verify_api import BASE
    request = urllib.request.Request(BASE + "/api/reservations", json.dumps(payload).encode(), headers)
    try:
        response = client.opener.open(request, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        return response.code


def verify():
    users = [Client("user:user-demo") for _ in range(2)]
    admin = Client("admin:admin-demo")
    for client in [*users, admin]:
        client.csrf()
    item = dict(assetCode="TEST-" + uuid4().hex[:8], name="Test meter " + uuid4().hex[:8], location="Test lab",
                status="AVAILABLE", totalUnits=1)
    created = admin.request("POST", EQUIPMENT, 201, item)
    path = EQUIPMENT + "/" + str(created["id"])
    request = dict(equipmentId=created["id"], quantity=1, borrowerName="Demo Student",
                   yearLevel="1st Year", course="Engineering", subject="Circuits",
                   useDate=str(date.today() + timedelta(days=1)))
    users[0].request("POST", "/api/reservations", 400, dict(request, quantity=0))
    users[0].request("POST", "/api/reservations", 400, dict(request, quantity=4))
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda user: reserve(user, request), users))
    assert sorted(results) == [201, 409], results
    stock = admin.request("GET", path, 200)
    assert stock["availableUnits"] == 0 and stock["status"] == "RESERVED"
    mine = users[0].request("GET", "/api/reservations/mine", 200)
    assert sum(row["equipmentId"] == created["id"] for row in mine) == 1
    assert all(row["equipmentId"] != created["id"] for row in admin.request("GET", "/api/reservations/mine", 200))
    saved = next(row for row in mine if row["equipmentId"] == created["id"])
    detail = "/api/reservations/" + str(saved["id"])
    assert users[0].request("GET", detail, 200) == saved
    admin.request("GET", detail, 404)
    admin.request("DELETE", path, 409)
    admin.request("PUT", path, 409, dict(item, status="AVAILABLE"))
    users[0].request("PUT", detail + "/status/BORROWED", 403)
    admin.request("PUT", detail + "/status/BORROWED", 200)
    assert admin.request("GET", path, 200)["status"] == "BORROWED"
    admin.request("PUT", detail + "/status/RETURNED", 200)
    admin.request("PUT", detail + "/status/RETURNED", 409)
    assert admin.request("GET", path, 200)["availableUnits"] == 1
    again = users[0].request("POST", "/api/reservations", 201, request)
    assert again["subject"] == request["subject"]
    assert again["borrowerName"] == "User N. Demo"
    assert again["course"] == again["program"]
    assert date.fromisoformat(again["returnDate"]) == date.fromisoformat(request["useDate"]) + timedelta(days=3)
    cancel = f"/api/reservations/{again['id']}/status/CANCELLED"
    admin.request("PUT", cancel, 200)
    admin.request("PUT", cancel, 409)
    assert admin.request("GET", path, 200)["availableUnits"] == 1
    print("PASS: custodian permissions, pickup, return, cancellation and status conflict.")
    print("PASS: quantity limits, competing requests for the final unit, stock and per-account history.")

    # Two borrowed units leave one place, even for simultaneous requests for different items.
    extra = [admin.request("POST", EQUIPMENT, 201, dict(item, assetCode="TEST-" + uuid4().hex[:8], name="Limit meter " + uuid4().hex[:8], totalUnits=3))
             for _ in range(2)]
    double = users[0].request("POST", "/api/reservations", 201,
                              dict(request, equipmentId=extra[0]["id"], quantity=2))
    status_path = f"/api/reservations/{double['id']}/status/"
    admin.request("PUT", status_path + "BORROWED", 200)
    candidates = [request, dict(request, equipmentId=extra[1]["id"])]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(reserve, users, candidates))
    assert sorted(results) == [201, 409], results
    blocked = candidates[results.index(409)]
    users[0].request("POST", "/api/reservations", 409, blocked)
    admin.request("PUT", status_path + "RETURNED", 200)
    replacement = users[0].request("POST", "/api/reservations", 201,
                                   dict(request, equipmentId=extra[0]["id"], quantity=2))
    admin.request("PUT", f"/api/reservations/{replacement['id']}/status/CANCELLED", 200)
    for booking in users[0].request("GET", "/api/reservations/mine", 200):
        if booking["equipmentId"] == candidates[results.index(201)]["equipmentId"] and booking["status"] == "PENDING":
            admin.request("PUT", f"/api/reservations/{booking['id']}/status/CANCELLED", 200)
    full = users[0].request("POST", "/api/reservations", 201, dict(request, equipmentId=extra[1]["id"], quantity=3))
    admin.request("PUT", f"/api/reservations/{full['id']}/status/CANCELLED", 200)
    print("PASS: three-item borrower limit across equipment, concurrent bookings, returns and cancellations.")


if __name__ == "__main__":
    verify()
