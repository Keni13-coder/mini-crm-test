#!/usr/bin/env python3
"""
Инициализация демонстрационных данных
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def init_demo_data():
    print("🚀 Инициализация демонстрационных данных")
    print("=" * 50)
    
    # Операторы
    operators = [
        {"name": "Анна Смирнова", "active": True, "load_limit": 10},
        {"name": "Дмитрий Козлов", "active": True, "load_limit": 8},
        {"name": "Елена Волкова", "active": True, "load_limit": 12},
        {"name": "Михаил Орлов", "active": False, "load_limit": 5},  # неактивный
    ]
    
    created_operators = []
    for op_data in operators:
        response = requests.post(f"{BASE_URL}/api/operators/", json=op_data)
        if response.status_code == 200:
            operator = response.json()
            created_operators.append(operator)
            status = "✅" if operator['active'] else "⏸️"
            print(f"{status} Оператор: {operator['name']} (лимит: {operator['load_limit']})")
    
    # Источники
    sources = [
        {"name": "Telegram Bot", "code": "tg_bot"},
        {"name": "Website Contact Form", "code": "web_form"},
        {"name": "WhatsApp Bot", "code": "wa_bot"},
        {"name": "Email Campaign", "code": "email_camp"}
    ]
    
    created_sources = []
    for source_data in sources:
        response = requests.post(f"{BASE_URL}/api/sources/", json=source_data)
        if response.status_code == 200:
            source = response.json()
            created_sources.append(source)
            print(f"📱 Источник: {source['name']}")
    
    # Назначения операторов источникам
    assignments = [
        # Telegram Bot - все активные операторы с разными весами
        {
            "source_id": created_sources[0]["id"],
            "operators": [
                {"operator_id": created_operators[0]["id"], "weight": 3.0},  # Анна - высокий вес
                {"operator_id": created_operators[1]["id"], "weight": 2.0},  # Дмитрий - средний
                {"operator_id": created_operators[2]["id"], "weight": 1.0},  # Елена - низкий
            ]
        },
        # Website Form - только два оператора
        {
            "source_id": created_sources[1]["id"],
            "operators": [
                {"operator_id": created_operators[0]["id"], "weight": 1.0},
                {"operator_id": created_operators[2]["id"], "weight": 2.0},  # Елена - больший вес
            ]
        },
        # WhatsApp Bot - один оператор
        {
            "source_id": created_sources[2]["id"],
            "operators": [
                {"operator_id": created_operators[1]["id"], "weight": 1.0},
            ]
        }
    ]
    
    for assignment in assignments:
        response = requests.post(
            f"{BASE_URL}/api/sources/{assignment['source_id']}/operators",
            json={"operators": assignment["operators"]}
        )
        if response.status_code == 200:
            source_name = next(s['name'] for s in created_sources if s['id'] == assignment['source_id'])
            print(f"🔗 Назначены операторы для '{source_name}'")
    
    print(f"\n✅ Демонстрационные данные созданы!")
    print(f"📊 Операторов: {len(created_operators)}")
    print(f"📱 Источников: {len(created_sources)}")
    print(f"\n🌐 API документация: http://localhost:8000/docs")

if __name__ == "__main__":
    try:
        init_demo_data()
    except requests.exceptions.ConnectionError:
        print("❌ Не удается подключиться к серверу. Запустите: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"❌ Ошибка: {e}")