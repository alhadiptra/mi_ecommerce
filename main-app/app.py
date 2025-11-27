from flask import Flask, jsonify, render_template, request
import requests
from functools import lru_cache
import os

app = Flask(__name__)

product_service_host = "localhost" if os.getenv("HOSTNAME") is None else "product-service"
cart_service_host = "localhost" if os.getenv("HOSTNAME") is None else "cart-service"
review_service_host = "localhost" if os.getenv("HOSTNAME") is None else "review-service"


@lru_cache(maxsize=128)
def get_products(product_id):
    try:
        response = requests.get(f'http://{product_service_host}:3000/products/{product_id}')
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching product data: {e}")
        return {"error": "Failed to fetch product data"}

def get_carts(product_id):
    try:
        response = requests.get(f'http://{cart_service_host}:3002/cart/{product_id}')
        response.raise_for_status()
        data = response.json()

        # Jika format data valid
        if 'data' in data:
            cart_item = data['data']  

            # Jika datanya berupa dict (satu item)
            if isinstance(cart_item, dict) and 'quantity' in cart_item:
                return cart_item['quantity']   # Perbaikan utama

        return 0

    except requests.exceptions.RequestException as e:
        print(f"Error fetching cart data: {e}")
        return 0  # Jangan return dictionary error → harus return angka


def get_reviews(product_id):
    try:
        response = requests.get(f'http://{review_service_host}:3003/products/{product_id}/reviews')
        response.raise_for_status()
        data = response.json()

        return data.get('data',{
            "reviews": [], 
            "product": {}
            })
    except requests.exceptions.RequestException as e:
        print(f"Error fetching review data: {e}")
        return {"error": "Failed to fetch review data"}
    
@app.route('/products/<int:product_id>')
def get_product_info(product_id):
    product = get_products(product_id)
    cart = get_carts(product_id)
    review = get_reviews(product_id)

    combined_response = {
        "product": product if "error" not in product else None,
        "cart": cart,
        "reviews": review.get("reviews", []) if "error" not in review else []
    }

    if request.args.get('format') == 'json':
        return jsonify({
            "data": combined_response,
            "message": "Product data fetched successfully" 
        })

    return render_template(
    'product.html',
    product=product,
    cart=cart,
    reviews=review.get("reviews", [])
)

if __name__ == '__main__':
    app.run(host="0.0.0.0",port=3005, debug=True)

