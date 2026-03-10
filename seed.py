# seed.py
# Скрипт для заполнения базы данных тестовыми данными.
# Запуск: python seed.py

from app.core.database import SessionLocal, engine, Base
from app.models.models import Building, Activity, Organization, Phone

Base.metadata.create_all(bind=engine)


def seed():
    db = SessionLocal()
    try:
        if db.query(Building).count() > 0:
            print("База данных уже заполнена. Пропускаем.")
            return

        print("Заполняем базу данных тестовыми данными...")

        b1 = Building(address="г. Москва, ул. Ленина, 1", latitude=55.7558, longitude=37.6173)
        b2 = Building(address="г. Москва, ул. Тверская, 10", latitude=55.7651, longitude=37.6049)
        b3 = Building(address="г. Москва, Блюхера 32/1", latitude=55.8100, longitude=37.6300)
        db.add_all([b1, b2, b3])
        db.flush()
        print(f"  Создано зданий: 3")

        food = Activity(name="Еда", level=1)
        auto = Activity(name="Автомобили", level=1)
        db.add_all([food, auto])
        db.flush()

        meat = Activity(name="Мясная продукция", level=2, parent_id=food.id)
        dairy = Activity(name="Молочная продукция", level=2, parent_id=food.id)
        trucks = Activity(name="Грузовые", level=2, parent_id=auto.id)
        cars = Activity(name="Легковые", level=2, parent_id=auto.id)
        db.add_all([meat, dairy, trucks, cars])
        db.flush()

        parts = Activity(name="Запчасти", level=3, parent_id=cars.id)
        accessories = Activity(name="Аксессуары", level=3, parent_id=cars.id)
        db.add_all([parts, accessories])
        db.flush()
        print(f"  Создано видов деятельности: 8")

        org1 = Organization(name='ООО "Рога и Копыта"', building_id=b1.id)
        org1.phones = [Phone(number="2-222-222"), Phone(number="8-923-666-13-13")]
        org1.activities = [meat, dairy]  # несколько видов деятельности

        org2 = Organization(name='ИП Иванов Молочный', building_id=b2.id)
        org2.phones = [Phone(number="3-333-333")]
        org2.activities = [dairy]

        org3 = Organization(name='Автосалон Премиум', building_id=b3.id)
        org3.phones = [Phone(number="4-444-444"), Phone(number="5-555-555")]
        org3.activities = [cars, accessories]

        org4 = Organization(name='Грузоперевозки Экспресс', building_id=b1.id)
        org4.phones = [Phone(number="6-666-666")]
        org4.activities = [trucks]

        org5 = Organization(name='Мясокомбинат Северный', building_id=b2.id)
        org5.phones = [Phone(number="7-777-777")]
        org5.activities = [meat]

        db.add_all([org1, org2, org3, org4, org5])
        db.commit()
        print(f"  Создано организаций: 5")
        print("База данных успешно заполнена!")

    except Exception as e:
        db.rollback()
        print(f"Ошибка: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
