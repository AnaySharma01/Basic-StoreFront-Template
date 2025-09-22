from flask import Flask, render_template_string, session, redirect, url_for, request

app = Flask(__name__)
app.secret_key = "replace-this-with-a-secure-random-key"

# sample product data
products = [
{"id": 1, "name": "Coffee Mug", "price": 12.99, "desc": "Ceramic mug, 12oz", "image": "https://via.placeholder.com/150?text=Mug"},
{"id": 2, "name": "T-Shirt", "price": 19.99, "desc": "Soft cotton tee", "image": "https://via.placeholder.com/150?text=T-Shirt"},
{"id": 3, "name": "Sticker Pack", "price": 4.50, "desc": "Set of 6 vinyl stickers", "image": "https://via.placeholder.com/150?text=Stickers"}
]

# Base HTML layout with a placeholder for content
base_html = """
<!DOCTYPE html>
<html>
<head>
<title>My Storefront</title>
<style>
body { font-family: Arial, sans-serif; margin: 20px; }
header { margin-bottom: 20px; }
.product { display: inline-block; border: 1px solid #ddd; padding: 10px; margin: 10px; width: 200px; }
img { max-width: 100%; }
nav a { margin: 0 10px; }
</style>
</head>
<body>
<header>
<h1><a href="{{ url_for('index') }}">My Storefront</a></h1>
<nav>
<a href="{{ url_for('cart') }}">Cart ({{ cart_count }})</a>
</nav>
</header>

{{ content|safe }}

</body>
</html>
"""

@app.context_processor
def inject_cart_count():
    cart = session.get("cart", {})
    count = sum(cart.values())
    return dict(cart_count=count)

def render_page(content_html, **kwargs):
    """Helper to render a page with the base template."""
    return render_template_string(base_html, content=render_template_string(content_html, **kwargs))

@app.route("/")
def index():
    content = """
    <h2>Products</h2>
    {% for p in products %}
    <div class="product">
    <img src="{{ p.image }}" alt="{{ p.name }}">
    <h3>{{ p.name }}</h3>
    <p>${{ p.price }}</p>
    <p>{{ p.desc }}</p>
    <form action="{{ url_for('add_to_cart', product_id=p.id) }}" method="post">
    <button type="submit">Add to Cart</button>
    </form>
    </div>
    {% endfor %}
    """
    return render_page(content, products=products)

@app.route("/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    cart = session.get("cart", {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/cart")
def cart():
    cart = session.get("cart", {})
    items, total = [], 0
    for pid, qty in cart.items():
        p = next((x for x in products if x["id"] == int(pid)), None)
        if p:
            subtotal = p["price"] * qty
            items.append({"product": p, "qty": qty, "subtotal": subtotal})
            total += subtotal
            content = """
    <h2>Your Cart</h2>
    {% if items %}
    <ul>
    {% for i in items %}
    <li>{{ i.product.name }} (x{{ i.qty }}) - ${{ "%.2f"|format(i.subtotal) }}</li>
    {% endfor %}
    </ul>
    <p><strong>Total: ${{ "%.2f"|format(total) }}</strong></p>
    <a href="{{ url_for('checkout') }}">Checkout</a>
    {% else %}
    <p>Your cart is empty.</p>
    {% endif %}
    """
    return render_page(content, items=items, total=total)

@app.route("/checkout")
def checkout():
    content = """
    <h2>Checkout</h2>
    <p>This is a demo checkout page. Payment integration (Stripe, PayPal, etc.) can be added here.</p>
    <a href="{{ url_for('index') }}">Continue Shopping</a>
    """
    return render_page(content)

if __name__ == "__main__":
    app.run(debug=True)
