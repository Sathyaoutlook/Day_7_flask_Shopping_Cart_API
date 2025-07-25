from flask import Flask, request, jsonify

app = Flask(__name__)

cart_items = []
item_id_counter = 1

@app.route('/cart/items', methods=['GET'])
def get_cart_items():
    return jsonify(cart_items)

@app.route('/cart/items', methods=['POST'])
def add_cart_item():
    global item_id_counter
    data = request.get_json()
    
    if not all(k in data for k in ['product_name', 'quantity', 'price']):
        return jsonify({"error": "Missing required fields: product_name, quantity, price"}), 400
    
    try:
        quantity = int(data['quantity'])
        price = float(data['price'])
        if quantity <= 0 or price <= 0:
            raise ValueError("Quantity and price must be positive numbers.")
    except (ValueError, TypeError):
        return jsonify({"error": "Quantity must be an integer and price must be a float/integer, both positive."}), 400

    new_item = {
        "id": item_id_counter,
        "product_name": data['product_name'],
        "quantity": quantity,
        "price": price
    }
    cart_items.append(new_item)
    item_id_counter += 1
    return jsonify(new_item), 201

@app.route('/cart/items/<int:item_id>', methods=['PUT'])
def update_cart_item(item_id):
    item = next((i for i in cart_items if i['id'] == item_id), None)
    if not item:
        return jsonify({"error": "Item not found in cart"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided for update"}), 400

    if 'quantity' in data:
        try:
            quantity = int(data['quantity'])
            if quantity <= 0:
                return jsonify({"error": "Quantity must be positive."}), 400
            item['quantity'] = quantity
        except (ValueError, TypeError):
            return jsonify({"error": "Quantity must be an integer."}), 400
            
    if 'price' in data:
        try:
            price = float(data['price'])
            if price <= 0:
                return jsonify({"error": "Price must be positive."}), 400
            item['price'] = price
        except (ValueError, TypeError):
            return jsonify({"error": "Price must be a float/integer."}), 400

    if 'product_name' in data:
        item['product_name'] = data['product_name']

    return jsonify(item)

@app.route('/cart/items/<int:item_id>', methods=['DELETE'])
def remove_cart_item(item_id):
    global cart_items
    initial_len = len(cart_items)
    cart_items = [i for i in cart_items if i['id'] != item_id]
    if len(cart_items) < initial_len:
        return jsonify({"message": "Item removed from cart"}), 200
    return jsonify({"error": "Item not found in cart"}), 404

@app.route('/cart/total', methods=['GET'])
def get_cart_total():
    total_price = sum(item['quantity'] * item['price'] for item in cart_items)
    return jsonify({"total_price": round(total_price, 2)})

if __name__ == '__main__':
    app.run(debug=True)