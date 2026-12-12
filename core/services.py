from database import db


def create_product(name, buying_price, selling_price, quantity):
    return db.add_product(name, buying_price, selling_price, quantity)


def list_products():
    return db.get_products()


def find_products(query):
    return db.search_products(query)


def edit_product(product_id, name, buying_price, selling_price, quantity):
    db.update_product(product_id, name, buying_price, selling_price, quantity)


def remove_product(product_id):
    db.delete_product(product_id)


def sell_product(product_id, quantity):
    return db.process_sale(product_id, quantity)


def restock(product_id, quantity):
    db.restock_product(product_id, quantity)
