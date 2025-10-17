import psycopg2

conn = psycopg2.connect(host='localhost', port='5432',
                        user='postgres', dbname='myduka_db', password='Ambless@80')


cur = conn.cursor()

# displaying products


def get_products():
    cur.execute('select * from products')
    products = cur.fetchall()
    return products


# displaying sales
def get_sales():
    cur.execute('select * from sales')
    sales = cur.fetchall()
    return sales


# Sales per day
def get_daily_sales():
    query = """
        SELECT 
            s.created_at::date AS day,
            SUM(s.quantity * p.selling_price) AS total_sales
        FROM sales s
        JOIN products p ON s.pid = p.id
        GROUP BY s.created_at::date
        ORDER BY s.created_at::date;
    """
    cur.execute(query)
    results = cur.fetchall()
    return results
# sale per product


def get_sales_per_product():
    query = """
        SELECT 
            p.name AS product_name,
            SUM(s.quantity * p.selling_price) AS total_sales
        FROM sales s
        JOIN products p ON s.pid = p.id
        GROUP BY p.name
        ORDER BY total_sales DESC;
    """
    cur.execute(query)
    product_sales = cur.fetchall()
    return product_sales

# test1 = get_sales_per_product()
# product_name = [i[0] for i in test1]
# sales_made = [i[1] for i in test1]
# profit per day


def get_daily_profit():
    query = """
        SELECT 
            s.created_at::date AS day,
            SUM((p.selling_price - p.buying_price) * s.quantity) AS profit
        FROM sales s
        JOIN products p ON s.pid = p.id
        GROUP BY s.created_at::date
        ORDER BY s.created_at::date;
    """
    cur.execute(query)
    daily_profit = cur.fetchall()
    return daily_profit
# Profit per product


def get_profit_per_product():
    query = """
        SELECT 
            p.name AS product_name,
            SUM((p.selling_price - p.buying_price) * s.quantity) AS profit
        FROM sales s
        JOIN products p ON s.pid = p.id
        GROUP BY p.name
        ORDER BY profit DESC;
    """
    cur.execute(query)
    product_profit = cur.fetchall()
    return product_profit


# displaying stock
def get_stock():
    cur.execute('select * from stock')
    stock = cur.fetchall()
    return stock


# Available stock
def available_stock(pid):
    cur.execute(f"select sum(stock_quantity) from stock where pid = {pid}")
    total_stock = cur.fetchone()[0] or 0

    cur.execute(f"select sum(quantity) from sales where pid = {pid}")
    total_sales = cur.fetchone()[0] or 0

    return total_stock - total_sales
# Reduce stock after sale


def reduce_stock(pid, quantity):
    cur.execute(
        """
                UPDATE stock
                SET stock_quantity = stock_quantity - %s
                WHERE pid = %s
                """,
        (quantity, pid)
    )

# insert stock


def insert_stock(stock_values):
    cur.execute(f"insert into stock(pid,stock_quantity)values{stock_values}")
    conn.commit()


# insert products
def insert_products(product_values):
    cur.execute(
        f"insert into products(name,buying_price,selling_price)values{product_values}")
    conn.commit()


# insert into sales
def insert_sales(sales_values):
    cur.execute(f"insert into sales(pid,quantity)values{sales_values}")
    conn.commit()


def insert_user(user_details):
    cur.execute(
        f"insert into users(full_name,email,phone_number,password)values{user_details}")
    conn.commit()


def check_user(email):
    cur.execute("select * from users where email = %s", (email,))
    user = cur.fetchone()
    return user
