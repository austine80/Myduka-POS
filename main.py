from flask import Flask, render_template, request, redirect, url_for, flash, session
from database import get_products, get_sales, get_stock, insert_products, insert_sales, insert_stock, available_stock, check_user, insert_user, get_daily_sales, reduce_stock, get_sales_per_product, get_daily_profit, get_profit_per_product
from flask_bcrypt import Bcrypt
from functools import wraps
# Creating a flask instance
app = Flask(__name__)


bcrypt = Bcrypt(app)


app.secret_key = 'AmblessAmblessAmbless@80'

# http://127.0.0.1:5000/


# index route is rendered using a slash /           #unique routes
@app.route('/')
def home():
    return render_template('index.html')


def login_required(f):
    @wraps(f)
    def protected(*args, **kwargs):
        if 'email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return protected


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        registered_user = check_user(email)
        if not registered_user:
            flash("User doesn't exist,please register", "danger")
            return redirect(url_for('register'))
        else:
            if bcrypt.check_password_hash(registered_user[-1], password):
                flash("Logged in", "success")
                session["email"] = email
                return redirect(url_for('dashboard'))
            else:
                flash("Password incorrect,try again", "danger")

    return render_template('login.html')


@app.route('/products')  # decorator
def products():  # view function
    products = get_products()
    return render_template('products.html', products=products)

# inserting products


@app.route('/add_products', methods=['GET', 'POST'])
def add_products():
    product_name = request.form["product_name"]
    buying_price = request.form["buying_price"]
    selling_price = request.form["selling_price"]

    new_product = (product_name, buying_price, selling_price)
    insert_products(new_product)
    flash("product added sucessfully", "success")
    return redirect(url_for('products'))


@app.route('/sales')
def sales():
    sales = get_sales()
    products = get_products()
    daily_sales = get_daily_sales()
    return render_template('sales.html', sales=sales, products=products, daily_sales=daily_sales)


@app.route('/make_sale', methods=['GET', 'POST'])
def make_sale():
    pid = request.form["pid"]
    quantity = request.form["quantity"]
    new_sale = (pid, quantity)
    check_stock = available_stock(pid)
    if check_stock < float(quantity):
        flash("Insufficient stock", 'danger')
        return redirect(url_for('sales'))
    insert_sales(new_sale)
    reduce_stock(pid, quantity)
    flash("Sale made successfully and stock updated", "success")
    return redirect(url_for('sales'))


@app.route('/stock')
def stock():
    stock = get_stock()
    products = get_products()
    return render_template('stock.html', stock=stock, products=products)


@app.route('/add_stock', methods=['GET', 'POST'])
def add_stock():
    pid = request.form["pid"]
    stock_quantity = request.form["stock_quantity"]
    new_stock = (pid, stock_quantity)
    insert_stock(new_stock)
    flash("Stock added sucessfully", "success")
    return redirect(url_for('stock'))


@app.route('/dashboard')
def dashboard():
    daily_sales = get_daily_sales()
    product_sales = get_sales_per_product()
    daily_profit = get_daily_profit()
    profit_per_product = get_profit_per_product()

    product_names = [i[0] for i in product_sales]
    sales_per_p = [float(i[1]) for i in product_sales]
    profit_per_p = [float(i[1]) for i in profit_per_product]

    date = [str(i[0]) for i in daily_sales]
    sales_per_d = [float(i[1]) for i in daily_sales]
    profit_per_d = [float(i[1]) for i in daily_profit]

    return render_template('dashboard.html', product_names=product_names, sales_per_p=sales_per_p, profit_per_p=profit_per_p, date=date, sales_per_d=sales_per_d, profit_per_d=profit_per_d)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form['f_name']
        email = request.form['email']
        phone_number = request.form['phone']
        password = request.form['password']
        existing_user = check_user(email)

        if not existing_user:
            hashed_password = bcrypt.generate_password_hash(
                password).decode('utf-8')
            new_user = (full_name, email, phone_number, hashed_password)
            insert_user(new_user)
            flash("User registered successfully", 'success')
            return redirect(url_for('login'))
        else:
            flash("User already exists, please login", "danger")

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.pop('email', None)
    return redirect(url_for('login'))


app.run(debug=True)
