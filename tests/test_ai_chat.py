
import httpx

BASE_URL = "http://127.0.0.1:8000"

with httpx.Client(timeout=180) as client:

    response = client.post(
        BASE_URL + "/api/eval/token",
        json={
            "diet": "veg",
            "allergens": ["peanut"],
            "city": "Bengaluru",
            "budget": 300
        }
    )

    response.raise_for_status()

    headers = {
        "Authorization":
            "Bearer " + response.json()["token"]
    }

    messages = [
        "Find spicy vegetarian food under 300 rupees "
        "arriving within 30 minutes. No peanuts.",

        "Add one Mysore Masala Dosa Regular "
        "from Sweet Corner 85 to my cart "
        "and preview the order.",

        "YES"
    ]

    results = []

    for number, message in enumerate(messages, 1):

        print("\n" + "=" * 50)
        print("TURN:", number)
        print("USER:", message)

        response = client.post(
            BASE_URL + "/api/chat",
            headers=headers,
            json={"message": message}
        )

        print("STATUS:", response.status_code)
        response.raise_for_status()

        data = response.json()
        results.append(data)

        print("GENIE:", data["reply"])

        print("TOOLS:", [
            tool["tool"]
            for tool in data["tool_calls"]
        ])

        print("CART TOTAL:", data["cart"]["total"])

        if number < 3:
            assert not any(
                t["tool"] == "place_order"
                for t in data["tool_calls"]
            ), "Order placed before confirmation"

        if number == 2:
            assert data["cart"]["item_count"] == 1
            assert data["cart"]["total"] <= 300
            assert any(
                t["tool"] == "preview_order"
                and t["result"].get("confirmation_id")
                for t in data["tool_calls"]
            ), "Order preview missing"

    placed = [
        t for t in results[2]["tool_calls"]
        if t["tool"] == "place_order"
        and t["result"].get("order_id")
    ]

    assert placed, "Order placement failed"
    assert results[2]["cart"]["item_count"] == 0

    print("\nALL AI CHAT FLOW TESTS PASSED!")
