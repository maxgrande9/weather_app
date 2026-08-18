import os
import sys
import requests
from dotenv import load_dotenv

# Загружаем переменные из файла .env в наше приложение
load_dotenv()
API_KEY = os.getenv("API_KEY")

# Проверяем, что ключ вообще загрузился
if not API_KEY:
    print("❌ Ошибка: Не удалось загрузить API_KEY. Проверь файл .env")
    sys.exit(1) # Завершаем программу

def get_coordinates(city: str) -> tuple[float, float]:
    # limit=1 - просим API вернуть только один (самый релевантный) город
    url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={API_KEY}"
    
    try:
        response = requests.get(url)
        if response.status_code != 200:
            print(f"⚠️ Ошибка геокодера: Код {response.status_code}")
            return None
            
        data = response.json()
        if not data: # Если список пустой, значит город не найден
            print(f"🔍 Город '{city}' не найден. Проверь название.")
            return None
            
        # API возвращает список, берем первый элемент [0]
        lat = data[0]['lat']
        lon = data[0]['lon']
        return lat, lon
        
    except Exception as e:
        print(f"🌐 Сетевая ошибка при поиске города: {e}")
        return None

def get_weather_by_coordinates(lat: float, lon: float) -> dict:
    # Добавляем units=metric (для Цельсия) и lang=ru (для описания на русском)
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric&lang=ru"
    
    try:
        response = requests.get(url)
        if response.status_code == 401:
            print("🔑 Ошибка: Невалидный API-ключ! Возможно, он еще не активировался.")
            return None
        if response.status_code != 200:
            print(f"⚠️ Ошибка API погоды: Код {response.status_code}")
            return None
            
        return response.json()
        
    except Exception as e:
        print(f"🌐 Сетевая ошибка при запросе погоды: {e}")
        return None

if __name__ == "__main__":
    print("🌤️ Добро пожаловать в приложение погоды!")
    city_input = input("Введите название города: ")
    
    # 1. Получаем координаты
    coords = get_coordinates(city_input)
    
    if coords:
        lat, lon = coords # Распаковываем кортеж
        
        # 2. Получаем погоду по координатам
        weather_data = get_weather_by_coordinates(lat, lon)
        
        if weather_data:
            # 3. Достаем нужные данные из словаря
            # Структура ответа: main -> temp, weather -> [0] -> description
            temp = weather_data['main']['temp']
            desc = weather_data['weather'][0]['description']
            real_city_name = weather_data['name']
            
            # 4. Печатаем в требуемом формате
            print(f"Погода в {real_city_name}: {temp}°C, {desc}")