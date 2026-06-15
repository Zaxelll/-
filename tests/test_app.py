import os
import pytest
import tempfile
from app import app
import database

@pytest.fixture
def client():
    # Настраиваем изолированную временную БД для тестов
    db_fd, temp_db_path = tempfile.mkstemp()
    database.DATABASE = temp_db_path
    app.config['DATABASE'] = temp_db_path
    app.config['TESTING'] = True

    with app.test_client() as client:
        with app.app_context():
            database.init_db()
        yield client

    os.close(db_fd)
    os.unlink(temp_db_path)

# 1. Тест главной страницы (код ответа 200)
def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200

# 2. Тест добавления объекта - проверка, что объект появляется в БД
def test_add_wish(client):
    response = client.post('/add', data={
        'title': 'Игровая клавиатура',
        'price': '6000',
        'item_url': 'https://shop.ru'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    html_content = response.get_data(as_text=True)
    assert 'Игровая клавиатура' in html_content
    assert '6000' in html_content

# 3. Тест поиска/фильтрации (проверка возврата нужных записей)
def test_filter_wishes(client):
    # Добавляем два объекта
    client.post('/add', data={'title': 'Книга по Python', 'price': '1200', 'item_url': ''})
    client.post('/add', data={'title': 'Курс по Flask', 'price': '5000', 'item_url': ''})
    
    # Запрашиваем фильтр по статусу "В планах"
    response = client.get('/?status=В+планах')
    html_content = response.get_data(as_text=True)
    assert 'Книга по Python' in html_content
    assert 'Курс по Flask' in html_content

# 4. Тест обработки ошибки 404 при обращении к несуществующему ID
def test_404_error(client):
    response = client.get('/edit/9999')
    assert response.status_code == 404
    html_content = response.get_data(as_text=True)
    assert 'Такого желания не существует' in html_content

# 5. Тест на корректность данных - проверка, что функция валидации отклоняет пустое поле
def test_validation_rejects_empty(client):
    response = client.post('/add', data={
        'title': '', # Пустое название
        'price': '500',
        'item_url': ''
    }, follow_redirects=True)
    
    html_content = response.get_data(as_text=True)
    assert 'Название и цена обязательны для заполнения!' in html_content