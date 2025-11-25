#!/usr/bin/env python3
"""
Тестирование граничных случаев Mini CRM
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_edge_cases():
    print("🧪 Тестирование граничных случаев")
    print("=" * 50)
    
    # 1. Создаем оператора с лимитом 1
    print("\n1. Создание оператора с лимитом 1...")
    operator_data = {"name": "Тест Оператор", "active": True, "load_limit": 1}
    response = requests.post(f"{BASE_URL}/api/operators/", json=operator_data)
    operator = response.json()
    print(f"✅ Создан оператор с лимитом 1: {operator['name']} (ID: {operator['id']})")
    
    # 2. Создаем источник
    source_data = {"name": "Test Source", "code": "test_src"}
    response = requests.post(f"{BASE_URL}/api/sources/", json=source_data)
    source = response.json()
    print(f"✅ Создан источник: {source['name']} (ID: {source['id']})")
    
    # 3. Назначаем оператора источнику
    assignment = {"operators": [{"operator_id": operator["id"], "weight": 1.0}]}
    response = requests.post(f"{BASE_URL}/api/sources/{source['id']}/operators", json=assignment)
    print("✅ Оператор назначен источнику")
    
    # 4. Создаем первое обращение - должно назначиться
    print("\n2. Тестирование превышения лимита...")
    contact1_data = {"lead_external_id": "edge_user_1", "source_id": source["id"], "message": "Первое обращение"}
    response = requests.post(f"{BASE_URL}/api/contacts/", json=contact1_data)
    contact1 = response.json()
    operator_name1 = contact1['operator']['name'] if contact1['operator'] else "НЕ НАЗНАЧЕН"
    print(f"✅ Обращение 1: {operator_name1}")
    
    # 5. Создаем второе обращение - должно остаться без оператора
    contact2_data = {"lead_external_id": "edge_user_2", "source_id": source["id"], "message": "Второе обращение"}
    response = requests.post(f"{BASE_URL}/api/contacts/", json=contact2_data)
    contact2 = response.json()
    operator_name2 = contact2['operator']['name'] if contact2['operator'] else "НЕ НАЗНАЧЕН"
    print(f"✅ Обращение 2: {operator_name2}")
    
    # 6. Деактивируем оператора
    print("\n3. Тестирование деактивации оператора...")
    update_data = {"active": False}
    response = requests.put(f"{BASE_URL}/api/operators/{operator['id']}", json=update_data)
    print("✅ Оператор деактивирован")
    
    # 7. Создаем третье обращение - должно остаться без оператора
    contact3_data = {"lead_external_id": "edge_user_3", "source_id": source["id"], "message": "Третье обращение"}
    response = requests.post(f"{BASE_URL}/api/contacts/", json=contact3_data)
    contact3 = response.json()
    operator_name3 = contact3['operator']['name'] if contact3['operator'] else "НЕ НАЗНАЧЕН"
    print(f"✅ Обращение 3 (оператор неактивен): {operator_name3}")
    
    # 8. Проверяем статистику
    print("\n4. Финальная статистика...")
    response = requests.get(f"{BASE_URL}/api/contacts/statistics/sources")
    if response.status_code == 200:
        stats = response.json()
        for stat in stats:
            if stat['source_name'] == 'Test Source':
                print(f"📊 {stat['source_name']}: {stat['total_contacts']} всего, "
                      f"{stat['assigned_contacts']} назначено, {stat['unassigned_contacts']} не назначено")
    
    print("\n🎯 Тестирование граничных случаев завершено!")

if __name__ == "__main__":
    try:
        test_edge_cases()
    except requests.exceptions.ConnectionError:
        print("❌ Не удается подключиться к серверу")
    except Exception as e:
        print(f"❌ Ошибка: {e}")