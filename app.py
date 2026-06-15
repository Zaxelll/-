import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'some_really_long_and_secure_secret_key_here'
DATABASE = 'wishlist.db'

# Функция подключения к базе данных
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# Функция принудительного создания таблицы (теперь она прямо здесь)
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS wishes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price REAL NOT NULL,
            item_url TEXT,
            status TEXT NOT NULL DEFAULT 'В планах'
        )
    ''')
    conn.commit()
    conn.close()

# Инициализируем БД при старте приложения
init_db()

@app.route('/')
def index():
    status_filter = request.args.get('status', '')
    sort_by = request.args.get('sort', '')
    
    conn = get_db_connection()
    query = 'SELECT * FROM wishes WHERE 1=1'
    params = []
    
    if status_filter:
        query += ' AND status = ?'
        params.append(status_filter)
        
    if sort_by == 'price_asc':
        query += ' ORDER BY price ASC'
    elif sort_by == 'price_desc':
        query += ' ORDER BY price DESC'
        
    wishes = conn.execute(query, params).fetchall()
    total_cost = sum(wish['price'] for wish in wishes)
    conn.close()
    
    return render_template('index.html', 
                           wishes=wishes, 
                           total_cost=total_cost, 
                           current_status=status_filter, 
                           current_sort=sort_by)

@app.route('/add', methods=['GET', 'POST'])
def add_wish():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        price_str = request.form.get('price', '').strip()
        item_url = request.form.get('item_url', '').strip()
        
        if not title or not price_str:
            flash('Название и цена обязательны для заполнения!', 'danger')
            return redirect(url_for('add_wish'))
            
        try:
            price = float(price_str)
        except ValueError:
            flash('Цена должна быть числом!', 'danger')
            return redirect(url_for('add_wish'))

        conn = get_db_connection()
        conn.execute('INSERT INTO wishes (title, price, item_url) VALUES (?, ?, ?)',
                     (title, price, item_url))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
        
    return render_template('add.html')

@app.route('/edit/<int:wish_id>', methods=['GET', 'POST'])
def edit_wish(wish_id):
    conn = get_db_connection()
    wish = conn.execute('SELECT * FROM wishes WHERE id = ?', (wish_id,)).fetchone()
    
    if wish is None:
        conn.close()
        return render_template('404.html'), 404
        
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        price_str = request.form.get('price', '').strip()
        item_url = request.form.get('item_url', '').strip()
        status = request.form.get('status', 'В планах')
        
        if not title or not price_str:
            flash('Поля не могут быть пустыми!', 'danger')
            return redirect(url_for('edit_wish', wish_id=wish_id))
            
        conn.execute('UPDATE wishes SET title = ?, price = ?, item_url = ?, status = ? WHERE id = ?',
                     (title, float(price_str), item_url, status, wish_id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
        
    conn.close()
    return render_template('edit.html', wish=wish)

@app.route('/toggle/<int:wish_id>', methods=['POST'])
def toggle_status(wish_id):
    conn = get_db_connection()
    wish = conn.execute('SELECT status FROM wishes WHERE id = ?', (wish_id,)).fetchone()
    if wish:
        new_status = 'Куплено' if wish['status'] == 'В планах' else 'В планах'
        conn.execute('UPDATE wishes SET status = ? WHERE id = ?', (new_status, wish_id))
        conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:wish_id>', methods=['POST'])
def delete_wish(wish_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM wishes WHERE id = ?', (wish_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)