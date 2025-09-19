#!/usr/bin/env python3
"""Script to insert test data into MongoDB."""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import uuid

# Test data based on the SQL structure
test_questions = [
    {
        "id": str(uuid.uuid4()),
        "first_name": "Степан",
        "last_name": "Мальченков",
        "email": "stepan.malchenkov.slo@gmail.com",
        "phone": "89052955913",
        "region": "Obalno-kraška",
        "category": "categories.geographyNature",
        "question": "Какой самый высокий пик в Словении?",
        "answer_a": "Триглав",
        "answer_b": "Стол",
        "answer_c": "Шкоцьян",
        "answer_d": "Блед",
        "correct_answer": "a",
        "timestamp": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    },
    {
        "id": str(uuid.uuid4()),
        "first_name": "Анна",
        "last_name": "Новак",
        "email": "anna.novak@example.com",
        "phone": "+386123456789",
        "region": "Gorenjska",
        "category": "categories.history",
        "question": "В каком году Словения обрела независимость?",
        "answer_a": "1989",
        "answer_b": "1991",
        "answer_c": "1993",
        "answer_d": "1995",
        "correct_answer": "b",
        "timestamp": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    },
    {
        "id": str(uuid.uuid4()),
        "first_name": "Марко",
        "last_name": "Крањц",
        "email": "marko.kranjc@test.si",
        "phone": "+38640123456",
        "region": "Osrednja Slovenija",
        "category": "categories.culture",
        "question": "Какой город является столицей Словении?",
        "answer_a": "Марибор",
        "answer_b": "Цель",
        "answer_c": "Любляна",
        "answer_d": "Крань",
        "correct_answer": "c",
        "timestamp": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    },
    {
        "id": str(uuid.uuid4()),
        "first_name": "Мета",
        "last_name": "Жагар",
        "email": "meta.zagar@gmail.com",
        "phone": "+38651987654",
        "region": "Podravska",
        "category": "categories.food",
        "question": "Какое традиционное словенское блюдо готовят из гречневой каши?",
        "answer_a": "Штрукли",
        "answer_b": "Жганци",
        "answer_c": "Постица",
        "answer_d": "Кмецка солата",
        "correct_answer": "b",
        "timestamp": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    },
    {
        "id": str(uuid.uuid4()),
        "first_name": "Янез",
        "last_name": "Коваче",
        "email": "janez.kovac@outlook.com",
        "phone": "+38641555333",
        "region": "Primorsko-notranjska",
        "category": "categories.nature",
        "question": "Какие пещеры в Словении внесены в список ЮНЕСКО?",
        "answer_a": "Постойнска яма",
        "answer_b": "Шкоцьянске яме",
        "answer_c": "Вилениска яма",
        "answer_d": "Планинска яма",
        "correct_answer": "b",
        "timestamp": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
]

async def insert_test_data():
    # Connect to MongoDB
    mongo_url = "mongodb://localhost:27017"
    client = AsyncIOMotorClient(mongo_url)
    db = client["test_database"]
    
    try:
        # Clear existing data
        await db.questions.delete_many({})
        print("Cleared existing questions")
        
        # Insert test data
        result = await db.questions.insert_many(test_questions)
        print(f"Inserted {len(result.inserted_ids)} test questions")
        
        # Verify insertion
        count = await db.questions.count_documents({})
        print(f"Total questions in database: {count}")
        
    except Exception as e:
        print(f"Error inserting test data: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(insert_test_data())