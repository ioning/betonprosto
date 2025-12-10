from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import re
import time
import random
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///concrete.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Supplier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    website = db.Column(db.String(100))
    rating = db.Column(db.Float, default=0.0)
    
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float)
    
class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    author = db.Column(db.String(50), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    text = db.Column(db.Text, nullable=False)
    date = db.Column(db.String(20))

@app.route('/')
def index():
    suppliers = Supplier.query.order_by(Supplier.rating.desc()).all()
    
    # Рассчитываем общую статистику
    products_count = Product.query.count()
    reviews_count = Review.query.count()
    
    # Добавляем дополнительную информацию для шаблона
    for supplier in suppliers:
        supplier.products = Product.query.filter_by(supplier_id=supplier.id).limit(3).all()
        supplier.review_count = Review.query.filter_by(supplier_id=supplier.id).count()
    
    return render_template(
        'index.html', 
        suppliers=suppliers,
        products_count=products_count,
        reviews_count=reviews_count,
        datetime=datetime
    )

@app.route('/supplier/<int:id>')
def supplier(id):
    supplier = Supplier.query.get_or_404(id)
    products = Product.query.filter_by(supplier_id=id).all()
    reviews = Review.query.filter_by(supplier_id=id).order_by(Review.date.desc()).all()
    return render_template('supplier.html', 
                           supplier=supplier, 
                           products=products, 
                           reviews=reviews)

@app.route('/add_review/<int:supplier_id>', methods=['POST'])
def add_review(supplier_id):
    author = request.form['author']
    rating = int(request.form['rating'])
    text = request.form['text']
    
    new_review = Review(
        supplier_id=supplier_id,
        author=author,
        rating=rating,
        text=text,
        date=datetime.now().strftime("%d.%m.%Y")
    )
    
    db.session.add(new_review)
    db.session.commit()
    
    supplier = Supplier.query.get(supplier_id)
    reviews = Review.query.filter_by(supplier_id=supplier_id).all()
    if reviews:
        total_rating = sum([r.rating for r in reviews])
        supplier.rating = round(total_rating / len(reviews), 1)
        db.session.commit()
    
    return redirect(url_for('supplier', id=supplier_id))

def parse_udarnik_spb():
    """Парсинг сайта https://udarnik.spb.ru/ceny/"""
    url = "https://udarnik.spb.ru/ceny/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7'
    }
    
    try:
        logging.info(f"Начало парсинга: {url}")
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Создаем поставщика
        name = "Ударник"
        phone = "+7 (812) 611-08-08"
        address = "Санкт-Петербург, ул. Ватутина, д. 12"
        
        existing = Supplier.query.filter_by(name=name).first()
        if existing:
            logging.info(f"Поставщик уже существует: {name}")
            return True
            
        supplier = Supplier(
            name=name,
            address=address,
            phone=phone,
            website=url,
            rating=4.8
        )
        db.session.add(supplier)
        db.session.commit()
        
        # Парсим цены на бетон - обновленные селекторы
        prices_section = soup.find('div', class_='price-list')
        if not prices_section:
            prices_section = soup.find('section', id='prices')
            
        if prices_section:
            products = prices_section.find_all('div', class_=re.compile(r'price-item|product-card'))
            logging.info(f"Найдено элементов: {len(products)}")
            
            for product in products:
                try:
                    name_elem = product.find('h3') or product.find('div', class_=re.compile(r'title|name'))
                    price_elem = product.find('div', class_=re.compile(r'price|value'))
                    
                    if name_elem and price_elem:
                        product_name = name_elem.text.strip()
                        price_text = price_elem.text.strip().replace(' ', '').replace('руб.', '')
                        
                        # Извлекаем число из цены
                        price_match = re.search(r'(\d+)', price_text)
                        if price_match:
                            price = float(price_match.group(1))
                            
                            new_product = Product(
                                supplier_id=supplier.id,
                                name=product_name,
                                price=price
                            )
                            db.session.add(new_product)
                            logging.info(f"Добавлен продукт: {product_name} - {price}")
                except Exception as e:
                    logging.error(f"Ошибка при парсинге продукта: {e}")
        else:
            logging.warning("Секция с ценами не найдена")
        
        db.session.commit()
        logging.info(f"Добавлен поставщик: {name} с {Product.query.filter_by(supplier_id=supplier.id).count()} продуктами")
        return True
        
    except Exception as e:
        logging.error(f"Ошибка парсинга {url}: {str(e)}")
        return False

def parse_beton47():
    """Парсинг сайта https://beton47.ru/"""
    url = "https://beton47.ru/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7'
    }
    
    try:
        logging.info(f"Начало парсинга: {url}")
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Создаем поставщика
        name = "Бетон47"
        phone = "+7 (812) 611-11-11"
        address = "Санкт-Петербург, пр. Энергетиков, 10"
        
        existing = Supplier.query.filter_by(name=name).first()
        if existing:
            logging.info(f"Поставщик уже существует: {name}")
            return True
            
        supplier = Supplier(
            name=name,
            address=address,
            phone=phone,
            website=url,
            rating=4.7
        )
        db.session.add(supplier)
        db.session.commit()
        
        # Парсим цены на бетон - обновленные селекторы
        price_table = soup.find('table', class_='table-price')
        if not price_table:
            price_table = soup.find('div', class_='price-table')
            
        if price_table:
            rows = price_table.find_all('tr')[1:]  # Пропускаем заголовок
            for row in rows:
                try:
                    cells = row.find_all('td')
                    if len(cells) >= 2:
                        product_name = cells[0].text.strip()
                        price_text = cells[1].text.strip().replace(' ', '').replace('руб.', '')
                        
                        # Извлекаем число из цены
                        price_match = re.search(r'(\d+)', price_text)
                        if price_match:
                            price = float(price_match.group(1))
                            
                            new_product = Product(
                                supplier_id=supplier.id,
                                name=product_name,
                                price=price
                            )
                            db.session.add(new_product)
                except Exception as e:
                    logging.error(f"Ошибка при парсинге продукта: {e}")
        else:
            logging.warning("Таблица с ценами не найдена")
        
        db.session.commit()
        logging.info(f"Добавлен поставщик: {name} с {Product.query.filter_by(supplier_id=supplier.id).count()} продуктами")
        return True
        
    except Exception as e:
        logging.error(f"Ошибка парсинга {url}: {str(e)}")
        return False

def parse_prom_beton():
    """Парсинг сайта https://spb.prom-beton.ru/"""
    url = "https://spb.prom-beton.ru/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7'
    }
    
    try:
        logging.info(f"Начало парсинга: {url}")
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Создаем поставщика
        name = "ПромБетон СПб"
        phone = "+7 (812) 333-44-55"
        address = "Санкт-Петербург, ул. Промышленная, 5"
        
        existing = Supplier.query.filter_by(name=name).first()
        if existing:
            logging.info(f"Поставщик уже существует: {name}")
            return True
            
        supplier = Supplier(
            name=name,
            address=address,
            phone=phone,
            website=url,
            rating=4.6
        )
        db.session.add(supplier)
        db.session.commit()
        
        # Парсим цены на бетон - обновленные селекторы
        price_section = soup.find('div', class_='price-block')
        if not price_section:
            price_section = soup.find('section', id='price')
            
        if price_section:
            items = price_section.find_all('div', class_=re.compile(r'price-item|product-item'))
            for item in items:
                try:
                    name_elem = item.find('h3') or item.find('div', class_=re.compile(r'title|name'))
                    price_elem = item.find('div', class_=re.compile(r'price|value'))
                    
                    if name_elem and price_elem:
                        product_name = name_elem.text.strip()
                        price_text = price_elem.text.strip().replace(' ', '').replace('руб.', '')
                        
                        # Извлекаем число из цены
                        price_match = re.search(r'(\d+)', price_text)
                        if price_match:
                            price = float(price_match.group(1))
                            
                            new_product = Product(
                                supplier_id=supplier.id,
                                name=product_name,
                                price=price
                            )
                            db.session.add(new_product)
                except Exception as e:
                    logging.error(f"Ошибка при парсинге продукта: {e}")
        else:
            logging.warning("Секция с ценами не найдена")
        
        db.session.commit()
        logging.info(f"Добавлен поставщик: {name} с {Product.query.filter_by(supplier_id=supplier.id).count()} продуктами")
        return True
        
    except Exception as e:
        logging.error(f"Ошибка парсинга {url}: {str(e)}")
        return False

def parse_spbbeton():
    """Парсинг сайта https://spbbeton.com/"""
    url = "https://spbbeton.com/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7'
    }
    
    try:
        logging.info(f"Начало парсинга: {url}")
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Создаем поставщика
        name = "СПбБетон"
        phone = "+7 (812) 600-00-00"
        address = "Санкт-Петербург, ул. Заводская, 8"
        
        existing = Supplier.query.filter_by(name=name).first()
        if existing:
            logging.info(f"Поставщик уже существует: {name}")
            return True
            
        supplier = Supplier(
            name=name,
            address=address,
            phone=phone,
            website=url,
            rating=4.9
        )
        db.session.add(supplier)
        db.session.commit()
        
        # Парсим цены на бетон - обновленные селекторы
        price_table = soup.find('table', class_='price-table')
        if not price_table:
            price_table = soup.find('div', class_='price-list')
            
        if price_table:
            rows = price_table.find_all('tr')[1:]  # Пропускаем заголовок
            for row in rows:
                try:
                    cells = row.find_all('td')
                    if len(cells) >= 2:
                        product_name = cells[0].text.strip()
                        price_text = cells[1].text.strip().replace(' ', '').replace('руб.', '')
                        
                        # Извлекаем число из цены
                        price_match = re.search(r'(\d+)', price_text)
                        if price_match:
                            price = float(price_match.group(1))
                            
                            new_product = Product(
                                supplier_id=supplier.id,
                                name=product_name,
                                price=price
                            )
                            db.session.add(new_product)
                except Exception as e:
                    logging.error(f"Ошибка при парсинге продукта: {e}")
        else:
            logging.warning("Таблица с ценами не найдена")
        
        db.session.commit()
        logging.info(f"Добавлен поставщик: {name} с {Product.query.filter_by(supplier_id=supplier.id).count()} продуктами")
        return True
        
    except Exception as e:
        logging.error(f"Ошибка парсинга {url}: {str(e)}")
        return False

def generate_sample_reviews():
    """Генерация тестовых отзывов для существующих поставщиков"""
    review_authors = ["Иван Иванов", "Петр Петров", "Сергей Сидоров", 
                     "Алексей Алексеев", "Мария Смирнова", "Ольга Иванова",
                     "Дмитрий Васильев", "Анна Кузнецова", "Андрей Павлов"]
    
    review_texts = [
        "Отличное качество бетона и быстрая доставка!",
        "Хороший сервис, но немного завышены цены",
        "Лучший бетон в городе, рекомендую!",
        "Доставили вовремя, качество на высоте",
        "Цены приемлемые, качество соответствует",
        "Не понравилось обслуживание, но бетон хороший",
        "Очень доволен сотрудничеством",
        "Были небольшие задержки с доставкой, но в целом нормально",
        "Отличное соотношение цена/качество",
        "Бетон соответствовал всем требованиям"
    ]
    
    suppliers = Supplier.query.all()
    for supplier in suppliers:
        # Создаем 3-5 отзывов для каждого поставщика
        for _ in range(random.randint(3, 5)):
            review = Review(
                supplier_id=supplier.id,
                author=random.choice(review_authors),
                rating=random.randint(4, 5),
                text=random.choice(review_texts),
                date=f"{random.randint(1,28)}.{random.randint(1,12)}.2023"
            )
            db.session.add(review)
    
    db.session.commit()
    logging.info(f"Создано {len(suppliers)*3}-{len(suppliers)*5} тестовых отзывов")
    
    # Обновляем рейтинги поставщиков
    for supplier in suppliers:
        reviews = Review.query.filter_by(supplier_id=supplier.id).all()
        if reviews:
            total_rating = sum([r.rating for r in reviews])
            supplier.rating = round(total_rating / len(reviews), 1)
    db.session.commit()

def initialize_database():
    with app.app_context():
        db.create_all()
        if Supplier.query.count() == 0:
            logging.info("Попытка парсинга реальных данных...")
            
            # Парсим все сайты с задержками
            parsers = [parse_udarnik_spb, parse_beton47, parse_prom_beton, parse_spbbeton]
            for parser in parsers:
                try:
                    # Добавляем случайную задержку между запросами
                    time.sleep(random.uniform(2, 5))
                    parser()
                except Exception as e:
                    logging.error(f"Ошибка при выполнении парсера: {str(e)}")
            
            # Если нет поставщиков, создаем тестового
            if Supplier.query.count() == 0:
                logging.info("Парсинг не удался, создаем тестового поставщика")
                supplier = Supplier(
                    name="БетонСПб",
                    address="Санкт-Петербург, ул. Промышленная, 15",
                    phone="+7 (812) 123-45-67",
                    website="https://betonspb.ru",
                    rating=4.5
                )
                db.session.add(supplier)
                db.session.commit()
                
                # Добавляем продукты
                products = [
                    ("Бетон М300", 4500.0),
                    ("Бетон М250", 4200.0),
                    ("Бетон М200", 3900.0)
                ]
                
                for name, price in products:
                    product = Product(
                        supplier_id=supplier.id,
                        name=name,
                        price=price
                    )
                    db.session.add(product)
                
                db.session.commit()
            
            # Добавляем отзывы для всех поставщиков
            generate_sample_reviews()
            logging.info("Инициализация данных завершена")

if __name__ == '__main__':
    initialize_database()
    app.run(debug=True)
