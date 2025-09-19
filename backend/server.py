from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import aiomysql
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import secrets


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MySQL connection pool
mysql_pool = None

async def get_mysql_pool():
    global mysql_pool
    if mysql_pool is None:
        mysql_pool = await aiomysql.create_pool(
            host=os.environ['DB_HOST'],
            port=3306,
            user=os.environ['DB_USER'],
            password=os.environ['DB_PASSWORD'],
            db=os.environ['DB_NAME'],
            charset='utf8mb4',
            autocommit=True
        )
    return mysql_pool

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Basic Auth for admin
security = HTTPBasic()

# Admin credentials (hardcoded as requested)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "ba7a7m1ZX3"


# Models
class Question(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    phone: str
    region: str
    category: str
    question: str
    answer_a: str
    answer_b: str
    answer_c: str
    answer_d: str
    correct_answer: str
    timestamp: datetime
    created_at: datetime
    updated_at: datetime


class QuestionCreate(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: str
    region: str
    category: str
    question: str
    answer_a: str
    answer_b: str
    answer_c: str
    answer_d: str
    correct_answer: str


class AdminLogin(BaseModel):
    username: str
    password: str


class AdminResponse(BaseModel):
    success: bool
    message: str


def get_current_admin(credentials: HTTPBasicCredentials = Depends(security)):
    is_correct_username = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    is_correct_password = secrets.compare_digest(credentials.password, ADMIN_PASSWORD)
    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


# Routes
@api_router.get("/")
async def root():
    return {"message": "QuizIQ Admin Panel API"}


@api_router.post("/admin/login", response_model=AdminResponse)
async def admin_login(login_data: AdminLogin):
    if login_data.username == ADMIN_USERNAME and login_data.password == ADMIN_PASSWORD:
        return AdminResponse(success=True, message="Login successful")
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")


@api_router.get("/admin/questions", response_model=List[Question])
async def get_questions(admin: str = Depends(get_current_admin)):
    try:
        questions = await db.questions.find().to_list(1000)
        return [Question(**question) for question in questions]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching questions: {str(e)}")


@api_router.post("/admin/questions", response_model=Question)
async def create_question(question_data: QuestionCreate, admin: str = Depends(get_current_admin)):
    try:
        question_dict = question_data.dict()
        question_dict['id'] = str(uuid.uuid4())
        question_dict['timestamp'] = datetime.utcnow()
        question_dict['created_at'] = datetime.utcnow()
        question_dict['updated_at'] = datetime.utcnow()
        
        question_obj = Question(**question_dict)
        await db.questions.insert_one(question_obj.dict())
        return question_obj
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating question: {str(e)}")


@api_router.delete("/admin/questions/{question_id}")
async def delete_question(question_id: str, admin: str = Depends(get_current_admin)):
    try:
        result = await db.questions.delete_one({"id": question_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Question not found")
        return {"message": "Question deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting question: {str(e)}")


@api_router.get("/admin/stats")
async def get_admin_stats(admin: str = Depends(get_current_admin)):
    try:
        total_questions = await db.questions.count_documents({})
        
        # Count by region
        regions_pipeline = [
            {"$group": {"_id": "$region", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        regions = await db.questions.aggregate(regions_pipeline).to_list(None)
        
        # Count by category
        categories_pipeline = [
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        categories = await db.questions.aggregate(categories_pipeline).to_list(None)
        
        return {
            "total_questions": total_questions,
            "regions": regions,
            "categories": categories
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stats: {str(e)}")


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()