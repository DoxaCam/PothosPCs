
from flask import Flask
from routes.main import main
from routes.products import products
from routes.customers import customers
from routes.cart import cart
from routes.admin import admin

app = Flask(__name__)
app.secret_key = "4d9f0017953cca3d9ef11636adeb01bd0151f9b270cceb7075ca05caee7aca43"

# Cap upload size (PC images in the admin "Add PC" form)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

app.register_blueprint(main)
app.register_blueprint(products)
app.register_blueprint(customers)
app.register_blueprint(cart)
app.register_blueprint(admin, url_prefix="/admin")

if __name__ == "__main__":
    app.run(debug=True)
