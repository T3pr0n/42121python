import re
import time
import random
import asyncio
from abc import ABC, abstractmethod
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ---------------------------------- Токен бота ----------------------------------
# Замените на ваш реальный токен, полученный от @BotFather
BOT_TOKEN = "8418769457:AAF9xerv6pSXcboiarQjoEyDyY4vfo97J5g"

# ---------------------------------- Алгоритмы ----------------------------------
def linear_search(arr, target):
    """Линейный поиск: возвращает индекс и количество сравнений."""
    comparisons = 0
    for i, val in enumerate(arr):
        comparisons += 1
        if val == target:
            return i, comparisons
    return -1, comparisons

def bubble_sort(arr):
    """Сортировка пузырьком: возвращает отсортированный список и количество перестановок."""
    a = arr.copy()
    n = len(a)
    swaps = 0
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
    return a, swaps

def parse_list(text: str):
    """Преобразует строку вида '5,2,8,1,9' в список чисел."""
    try:
        return [int(x.strip()) for x in text.split(',')]
    except:
        return None

def generate_random_list(size):
    """Генерирует случайный список целых чисел."""
    return [random.randint(1, 100) for _ in range(size)]

# ---------------------------------- ООП. Транспорт ----------------------------------
class Vehicle:
    """Базовый класс Vehicle (из 2-го скриншота)"""
    def __init__(self, brand, speed):
        self.brand = brand
        self.speed = speed

    def info(self):
        return f"🚗 Транспорт: {self.brand}, скорость {self.speed} км/ч"

class Transport(ABC):
    """Абстрактный класс с методом move()"""
    @abstractmethod
    def move(self):
        pass

class Car(Transport, Vehicle):
    """Наследник Transport и Vehicle, реализует move()"""
    def __init__(self, brand, speed, fuel):
        Vehicle.__init__(self, brand, speed)
        self.__fuel = fuel          # инкапсуляция (приватный атрибут)
        self.__speed = speed        # инкапсуляция скорости (по заданию)

    def move(self):
        return f"🚗 {self.brand} едет со скоростью {self.speed} км/ч, расход топлива {self.__fuel} л/100км."

    def get_fuel(self):
        return self.__fuel

    def set_fuel(self, value):
        if value > 0:
            self.__fuel = value

class Bike(Transport, Vehicle):
    """Наследник Transport и Vehicle, реализует move()"""
    def __init__(self, brand, speed, has_bell):
        Vehicle.__init__(self, brand, speed)
        self.has_bell = has_bell
        self.__speed = speed

    def move(self):
        bell = " 🛎️" if self.has_bell else ""
        return f"🚲 {self.brand} едет со скоростью {self.speed} км/ч{bell}."

# ---------------------------------- Регулярные выражения для email ----------------------------------
EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

def extract_emails(text):
    """Возвращает список всех email-адресов в тексте."""
    return re.findall(EMAIL_REGEX, text)

# ---------------------------------- Обработчики команд ----------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Привет! Я демонстрирую три темы:\n"
        "1️⃣ Алгоритмы (линейный поиск, пузырьковая сортировка)\n"
        "2️⃣ ООП (наследование, полиморфизм, инкапсуляция) – классы транспорта\n"
        "3️⃣ Регулярные выражения – поиск email-адресов\n\n"
        "📌 Доступные команды:\n"
        "/linearsearch <список> <цель> \nпример: /linearsearch 5,2,8,1,9 8\n"
        "/bubblesort <список>          \nпример: /bubblesort 5,2,8,1,9\n"
        "/compare                      \nсравнить алгоритмы на случайных данных\n"
        "/vehicle                      \nдемонстрация Vehicle\n"
        "/transport                    \nдемонстрация Car и Bike (полиморфизм)\n"
        "/emails <текст>               \nнайти все email в тексте\n"
        "/help                         \nпоказать это сообщение"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def linearsearch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("❌ Использование: /linearsearch 5,2,8,1,9 8")
        return
    list_str = args[0]
    target_str = args[1]
    arr = parse_list(list_str)
    if arr is None:
        await update.message.reply_text("❌ Неверный формат списка. Пример: 5,2,8,1,9")
        return
    try:
        target = int(target_str)
    except:
        await update.message.reply_text("❌ Цель должна быть целым числом.")
        return

    idx, comps = linear_search(arr, target)

    if idx != -1:
        msg = f"✅ Элемент {target} найден на индексе {idx}.\nСравнений: {comps}"
    else:
        msg = f"❌ Элемент {target} не найден.\nСравнений: {comps}"
    await update.message.reply_text(msg)

async def bubblesort(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if not args:
        await update.message.reply_text("❌ Использование: /bubblesort 5,2,8,1,9")
        return
    list_str = args[0]
    arr = parse_list(list_str)
    if arr is None:
        await update.message.reply_text("❌ Неверный формат списка. Пример: 5,2,8,1,9")
        return

    sorted_arr, swaps = bubble_sort(arr)

    msg = f"🔄 Исходный список: {arr}\n✅ Отсортированный: {sorted_arr}\nКоличество перестановок: {swaps}"
    await update.message.reply_text(msg)

async def compare(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сравнение эффективности на разных размерах входных данных."""
    sizes = [10, 50, 100, 200]
    result = "📊 Сравнение линейного поиска и пузырьковой сортировки\n"
    result += "(линейный поиск ищет число 50 в случайном списке)\n\n"
    for size in sizes:
        arr = generate_random_list(size)
        target = 50

        # Линейный поиск
        start = time.perf_counter()
        _, comps_search = linear_search(arr, target)
        time_search = (time.perf_counter() - start) * 1000

        # Пузырьковая сортировка
        start = time.perf_counter()
        _, swaps = bubble_sort(arr)
        time_sort = (time.perf_counter() - start) * 1000

        result += f"🔹 Размер списка: {size}\n"
        result += f"   Поиск: {time_search:.2f} мс, сравнений {comps_search}\n"
        result += f"   Сортировка: {time_sort:.2f} мс, перестановок {swaps}\n\n"

    await update.message.reply_text(result)

async def vehicle_demo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Демонстрация базового класса Vehicle."""
    v = Vehicle("Generic", 60)
    msg = f"🛞 Демонстрация Vehicle:\n{v.info()}"
    await update.message.reply_text(msg)

async def transport_demo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Демонстрация полиморфизма, наследования и инкапсуляции."""
    car = Car("Toyota Camry", 180, 8.5)
    bike = Bike("Giant Escape", 25, True)

    # Полиморфизм: оба объекта вызывают move()
    msg = "🚀 Полиморфизм: разные реализации move()\n\n"
    msg += f"{car.move()}\n"
    msg += f"{bike.move()}\n\n"
    msg += "🔒 Инкапсуляция: __fuel и __speed доступны через методы.\n"
    msg += f"Расход топлива (get_fuel): {car.get_fuel()} л/100км\n"
    msg += "Попытка прямого доступа к __fuel (должна вызвать ошибку, если раскомментировать):\n"
    msg += "car.__fuel → AttributeError (инкапсуляция работает)"
    await update.message.reply_text(msg)

async def emails(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Извлечение email-адресов из текста."""
    if not context.args:
        await update.message.reply_text("❌ Использование: /emails текст, содержащий email-адреса\nПример: /emails Контакты: john@example.com, anna@mail.ru")
        return
    text = " ".join(context.args)
    emails = extract_emails(text)
    if emails:
        msg = f"📧 Найдено {len(emails)} email-адресов:\n" + "\n".join(emails)
    else:
        msg = "❌ Email-адресов не найдено."
    await update.message.reply_text(msg)

# ---------------------------------- Запуск бота ----------------------------------
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Регистрация команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("linearsearch", linearsearch))
    app.add_handler(CommandHandler("bubblesort", bubblesort))
    app.add_handler(CommandHandler("compare", compare))
    app.add_handler(CommandHandler("vehicle", vehicle_demo))
    app.add_handler(CommandHandler("transport", transport_demo))
    app.add_handler(CommandHandler("emails", emails))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()