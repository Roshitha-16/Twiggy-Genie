
import httpx

BASE_URL = "http://127.0.0.1:8000"

client = httpx.Client(timeout=30)


def run_test():

    # 1. Generate evaluation token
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

    token = response.json()["token"]

    headers = {
        "Authorization": "Bearer " + token
    }

    print("1. Authentication: PASSED")

    # 2. Add dish to cart
    response = client.post(
        BASE_URL + "/api/cart/add",
        headers=headers,
        json={
            "dish_id": "D2114",
            "quantity": 1
        }
    )

    response.raise_for_status()
    assert response.json()["total"] == 272

    print("2. Add to cart: PASSED")

    # 3. Preview order
    response = client.post(
        BASE_URL + "/api/orders/preview",
        headers=headers
    )

    response.raise_for_status()

    preview = response.json()

    confirmation_id = preview["confirmation_id"]

    assert preview["total"] == 272

    print("3. Order preview: PASSED")

    # 4. Try placing without confirmation
    response = client.post(
        BASE_URL + "/api/orders/place",
        headers=headers,
        json={
            "confirmation_id": confirmation_id,
            "confirmed": False
        }
    )

    assert response.status_code == 400

    print("4. Unconfirmed order blocked: PASSED")

    # 5. Place confirmed order
    response = client.post(
        BASE_URL + "/api/orders/place",
        headers=headers,
        json={
            "confirmation_id": confirmation_id,
            "confirmed": True
        }
    )

    response.raise_for_status()

    order = response.json()

    order_id = order["order_id"]

    assert order["status"] == "PLACED"

    print("5. Order placement: PASSED")
    print("Order ID:", order_id)
    print("Total:", order["total"])

    # 6. Track order
    response = client.get(
        BASE_URL + "/api/orders/" + order_id,
        headers=headers
    )

    response.raise_for_status()

    assert response.json()["order_id"] == order_id

    print("6. Order tracking: PASSED")
    print("Status:", response.json()["status"])

    # 7. Block duplicate order
    response = client.post(
        BASE_URL + "/api/orders/place",
        headers=headers,
        json={
            "confirmation_id": confirmation_id,
            "confirmed": True
        }
    )

    assert response.status_code in (400, 409)

    print("7. Duplicate order blocked: PASSED")

    # 8. Cancel order
    response = client.post(
        BASE_URL + "/api/orders/" + order_id + "/cancel",
        headers=headers
    )

    response.raise_for_status()

    assert response.json()["status"] == "CANCELLED"

    print("8. Order cancellation: PASSED")

    # 9. Check cart is empty
    response = client.get(
        BASE_URL + "/api/cart",
        headers=headers
    )

    response.raise_for_status()

    assert response.json()["item_count"] == 0

    print("9. Cart cleared: PASSED")

    print("\nALL 9 TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_test()
