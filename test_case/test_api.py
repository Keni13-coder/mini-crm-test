#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы Mini CRM API
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_api():
    print("🚀 Тестирование Mini CRM API")
    print("=" * 50)
    
    # 1. Создаем операторов
    print("\n1. Создание операторов...")
    operators = [
        {"name": "Иван Иванов", "active": True, "load_limit": 3},
        {"name": "Мария Петрова", "active": True, "load_limit": 5},
        {"name": "Алексей Сидоров", "active": False, "load_limit": 2}  # неактивный
    ]
    
    created_operators = []
    for op_data in operators:
        response = requests.post(f"{BASE_URL}/api/operators/", json=op_data)
        if response.status_code == 200:
            operator = response.json()
            created_operators.append(operator)
            print(f"✅ Создан оператор: {operator['name']} (ID: {operator['id']})")
        else:
            print(f"❌ Ошибка создания оператора: {response.text}")
    
    # 2. Создаем источники
    print("\n2. Создание источников...")
    sources = [
        {"name": "Telegram Bot", "code": "tg_bot"},
        {"name": "Website Form", "code": "web_form"}
    ]
    
    created_sources = []
    for source_data in sources:
        response = requests.post(f"{BASE_URL}/api/sources/", json=source_data)
        if response.status_code == 200:
            source = response.json()
            created_sources.append(source)
            print(f"✅ Создан источник: {source['name']} (ID: {source['id']})")
        else:
            print(f"❌ Ошибка создания источника: {response.text}")
    
    # 3. Назначаем операторов источникам
    print("\n3. Назначение операторов источникам...")
    if created_operators and created_sources:
        # Для первого источника - два активных оператора с разными весами
        assignment1 = {
            "operators": [
                {"operator_id": created_operators[0]["id"], "weight": 2.0},  # Иван - больший вес
                {"operator_id": created_operators[1]["id"], "weight": 1.0}   # Мария - меньший вес
            ]
        }
        
        response = requests.post(
            f"{BASE_URL}/api/sources/{created_sources[0]['id']}/operators",
            json=assignment1
        )
        if response.status_code == 200:
            print(f"✅ Операторы назначены источнику '{created_sources[0]['name']}'")
        else:
            print(f"❌ Ошибка назначения: {response.text}")
    
    # 4. Создаем обращения и тестируем распределение
    print("\n4. Тестирование распределения обращений...")
    
    contacts_data = [
        {"lead_external_id": "user_001", "source_id": created_sources[0]["id"], "message": "Первое обращение"},
        {"lead_external_id": "user_002", "source_id": created_sources[0]["id"], "message": "Второе обращение"},
        {"lead_external_id": "user_003", "source_id": created_sources[0]["id"], "message": "Третье обращение"},
        {"lead_external_id": "user_001", "source_id": created_sources[0]["id"], "message": "Повторное обращение от user_001"},
        {"lead_external_id": "user_004", "source_id": created_sources[0]["id"], "message": "Четвертое обращение"},
        {"lead_external_id": "user_005", "source_id": created_sources[0]["id"], "message": "Пятое обращение"},
    ]
    
    created_contacts = []
    for contact_data in contacts_data:
        response = requests.post(f"{BASE_URL}/api/contacts/", json=contact_data)
        if response.status_code == 200:
            contact = response.json()
            created_contacts.append(contact)
            operator_name = contact['operator']['name'] if contact['operator'] else "НЕ НАЗНАЧЕН"
            print(f"✅ Обращение от {contact_data['lead_external_id']} → {operator_name}")
        else:
            print(f"❌ Ошибка создания обращения: {response.text}")
        
        time.sleep(0.1)  # Небольшая пауза между запросами
    
    # 5. Получаем статистику
    print("\n5. Статистика распределения...")
    
    # Статистика по операторам
    response = requests.get(f"{BASE_URL}/api/contacts/statistics/operators")
    if response.status_code == 200:
        stats = response.json()
        print("\n📊 Статистика по операторам:")
        for stat in stats:
            print(f"  {stat['operator_name']}: {stat['active_contacts']}/{stat['total_contacts']} "
                  f"(нагрузка: {stat['load_percentage']}%)")
    
    # Статистика по источникам
    response = requests.get(f"{BASE_URL}/api/contacts/statistics/sources")
    if response.status_code == 200:
        stats = response.json()
        print("\n📊 Статистика по источникам:")
        for stat in stats:
            print(f"  {stat['source_name']}: {stat['total_contacts']} всего, "
                  f"{stat['assigned_contacts']} назначено, {stat['unassigned_contacts']} не назначено")
    
    # 6. Проверяем лиды
    print("\n6. Проверка лидов...")
    response = requests.get(f"{BASE_URL}/api/leads/")
    if response.status_code == 200:
        leads = response.json()
        print(f"📋 Всего лидов: {len(leads)}")
        for lead in leads:
            print(f"  Лид {lead['external_id']}: {len(lead.get('contacts', []))} обращений")
    
    print("\n🎉 Тестирование завершено!")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Не удается подключиться к серверу. Убедитесь, что сервер запущен на http://localhost:8000")
    except Exception as e:
        print(f"❌ Ошибка: {e}")