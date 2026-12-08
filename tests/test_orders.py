from fastapi.testclient import TestClient
from unittest.mock import patch

def test_add_products_to_orders(
        test_client: TestClient, 
        test_product, 
        test_cart, 
        token
        ):
    headers={'Authorization': f'Bearer {token}'}
    with patch("app.services.order.event_publish_json") as notification:
        response = test_client.post("/orders", headers=headers)

    assert response.status_code == 200
    notification.assert_called_once()

    response2 = test_client.get(f"/products/{test_product['id']}")
    data = response2.json()
    
    assert response2.status_code == 200
    assert data['stock'] == 5

def test_create_order_notenouh_stock(
        test_client: TestClient,
        token,
        test_product,
        test_cart
):
    headers = {'Authorization': f"Bearer {token}"}

    response = test_client.patch(
        f"/products/{test_product['id']}",
        json={
            'stock': 2
        },
        headers=headers
    )
    
    response = test_client.post("/orders", headers=headers)
    assert response.status_code == 409

    response = test_client.get(f"/products/{test_product['id']}")
    assert response.status_code == 200
    assert response.json()['stock'] == 2


def test_cart_empty_after_order(test_client: TestClient, token, test_cart):
    with patch("app.services.order.event_publish_json") as notification:
        response = test_client.post("/orders", headers={
                                              'Authorization': f"Bearer {token}"
                                              }
                                )
    assert response.status_code == 200
    notification.assert_called_once()
    
    response = test_client.get("/carts-get", headers={
                                              'Authorization': f"Bearer {token}"
                                              }
                                )
    assert response.status_code == 200
    assert response.json() == []

def test_get_my_orders(test_client: TestClient, token, test_order):
    response = test_client.get("/my-orders",
                                headers={
                                    'Authorization': f'Bearer {token}'
                                }
                                    )
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_my_order(test_client: TestClient, token, test_order):
    response = test_client.get(f"/my-order/{test_order['id']}",
                                headers={
                                    'Authorization': f'Bearer {token}'
                                }
                                    )
    print(response.json())
    assert response.status_code == 200
    assert response.json()['status'] == 'pending'

def test_add_to_orders_notfound_cart(test_client: TestClient, token):
    response = test_client.post(f"/orders",
                                    headers={
                                        'Authorization': f'Bearer {token}'
                                    }
                                        )
    assert response.status_code == 404

def test_cancel_order(test_client: TestClient, test_order, token):
    with patch("app.services.order.event_publish_json") as notification:
        response = test_client.delete(f"/orders/{test_order['id']}",
                                        headers={
                                            'Authorization': f'Bearer {token}'
                                        }
                                            )
    assert response.status_code == 200
    notification.assert_called_once()
    data = response.json()
    assert test_order['status'] == 'pending'
    assert data['status'] == 'cancelled'