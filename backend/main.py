from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
import uvicorn
from datetime import datetime, timedelta
import jwt
import hashlib
import uuid

app = FastAPI(
    title="AgriSmart API",
    description="AI-powered agriculture management system for Smart India Hackathon 2025",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "http://localhost:3003"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()
SECRET_KEY = "your-secret-key-here"

# Models
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    region: str
    farm_size: float
    main_crops: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    region: str
    farm_size: float
    main_crops: str
    member_since: int
    predictions_count: int = 0
    accuracy_rate: str = "0%"
    last_prediction: str = "Never"
    created_at: datetime

# Mock database
users_db = {
    "farmer@agrismart.com": {
        "id": str(uuid.uuid4()),
        "name": "Demo Farmer",
        "email": "farmer@agrismart.com",
        "phone": "+91-9876543210",
        "region": "Maharashtra",
        "farm_size": 5.0,
        "main_crops": "Rice, Wheat, Cotton",
        "password": "harvest2024",
        "member_since": 2024,
        "predictions_count": 15,
        "accuracy_rate": "85%",
        "last_prediction": "2025-01-10",
        "created_at": datetime.now()
    }
}

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return users_db.get(email)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# Routes
@app.get("/")
async def root():
    return {
        "message": "AgriSmart API - Smart Irrigation and Crop Monitoring System",
        "version": "1.0.0",
        "project": "SIH25044",
        "hackathon": "Smart India Hackathon 2025",
        "documentation": "/docs",
        "endpoints": {
            "auth": "/api/auth",
            "predictions": "/api/predictions",
            "irrigation": "/api/irrigation",
            "dashboard": "/api/dashboard"
        }
    }

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/api/auth/login", response_model=TokenResponse)
async def login(user_login: UserLogin):
    user = users_db.get(user_login.email)
    if not user or user["password"] != user_login.password:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": user_login.email})
    user_data = {k: v for k, v in user.items() if k != "password"}
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_data
    }

@app.post("/api/auth/register", response_model=TokenResponse)
async def register(user_create: UserCreate):
    if user_create.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid.uuid4())
    users_db[user_create.email] = {
        "id": user_id,
        "name": user_create.name,
        "email": user_create.email,
        "phone": user_create.phone,
        "region": user_create.region,
        "farm_size": user_create.farm_size,
        "main_crops": user_create.main_crops,
        "password": user_create.password,
        "member_since": datetime.now().year,
        "predictions_count": 0,
        "accuracy_rate": "0%",
        "last_prediction": "Never",
        "created_at": datetime.now()
    }
    
    access_token = create_access_token(data={"sub": user_create.email})
    user_data = {k: v for k, v in users_db[user_create.email].items() if k != "password"}
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_data
    }

@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=404, detail="User not found")
    return current_user

@app.get("/api/dashboard/stats")
async def get_dashboard_stats(current_user: dict = Depends(get_current_user)):
    return {
        "total_predictions": current_user.get("predictions_count", 0),
        "accuracy_rate": current_user.get("accuracy_rate", "0%"),
        "last_prediction": current_user.get("last_prediction", "Never"),
        "irrigation_count": 8,
        "member_since": current_user.get("member_since", 2024),
        "recent_predictions": [],
        "models_available": 6,
        "crop_recommendations": 3,
        "yield_predictions": 5,
        "disease_detections": 2,
        "pest_classifications": 4
    }

@app.get("/api/dashboard/analytics")
async def get_crop_analytics(current_user: dict = Depends(get_current_user)):
    return [
        {
            "crop_type": "Rice",
            "total_area": 2.5,
            "avg_yield": 4.2,
            "disease_incidents": 1,
            "pest_incidents": 2,
            "irrigation_frequency": 3.5,
            "recommended_frequency": 4,
            "success_rate": 85.0,
            "soil_suitability": "Good"
        },
        {
            "crop_type": "Wheat",
            "total_area": 1.5,
            "avg_yield": 3.8,
            "disease_incidents": 0,
            "pest_incidents": 1,
            "irrigation_frequency": 2.8,
            "recommended_frequency": 3,
            "success_rate": 92.0,
            "soil_suitability": "Excellent"
        }
    ]

@app.get("/api/dashboard/overview")
async def get_dashboard_overview(current_user: dict = Depends(get_current_user)):
    return {
        "user_name": current_user.get("name", "Farmer"),
        "farm_size": current_user.get("farm_size", 0),
        "main_crops": current_user.get("main_crops", ""),
        "region": current_user.get("region", ""),
        "weather": {
            "temperature": 28,
            "humidity": 65,
            "rainfall": 0,
            "condition": "Sunny"
        },
        "alerts": [
            {
                "type": "irrigation",
                "message": "Rice field needs irrigation in 2 days",
                "priority": "medium"
            }
        ]
    }

@app.get("/api/weather/current")
async def get_current_weather(current_user: dict = Depends(get_current_user)):
    return {
        "location": current_user.get("region", "Maharashtra"),
        "temperature": 28,
        "humidity": 65,
        "rainfall": 0,
        "wind_speed": 12,
        "condition": "Sunny",
        "uv_index": 7,
        "visibility": 10,
        "pressure": 1013,
        "timestamp": datetime.now()
    }

# Mock prediction endpoints
@app.post("/api/predictions/yield")
async def predict_yield(data: Dict[str, Any], current_user: dict = Depends(get_current_user)):
    return {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "prediction_type": "yield",
        "crop_type": data.get("crop_type", "rice"),
        "predictions": {
            "predicted_yield": 4.2,
            "yield_category": "Good",
            "expected_harvest_date": "2025-04-15"
        },
        "confidence": 0.85,
        "recommendations": {
            "fertilizer": "Apply NPK 20-20-20",
            "irrigation": "Maintain soil moisture at 70%",
            "pest_control": "Monitor for brown plant hopper"
        },
        "model_info": {"model": "Decision Tree Regressor", "accuracy": "85%"},
        "created_at": datetime.now()
    }

@app.post("/api/predictions/pest")
async def predict_pest(data: Dict[str, Any], current_user: dict = Depends(get_current_user)):
    return {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "prediction_type": "pest",
        "crop_type": data.get("crop_type", "rice"),
        "predictions": {
            "pest_type": "Brown Plant Hopper",
            "severity": "Medium",
            "affected_area": "15%"
        },
        "confidence": 0.78,
        "recommendations": {
            "treatment": "Apply Imidacloprid 17.8% SL",
            "dosage": "0.5ml per liter of water",
            "frequency": "Spray every 10 days"
        },
        "created_at": datetime.now()
    }

# Missing endpoints that dashboard needs
@app.get("/api/market/prices")
async def get_market_prices(current_user: dict = Depends(get_current_user)):
    return {
        "prices": [
            {"crop": "Rice", "price": 2500, "unit": "per quintal", "change": "+5%"},
            {"crop": "Wheat", "price": 2200, "unit": "per quintal", "change": "-2%"},
            {"crop": "Cotton", "price": 5800, "unit": "per quintal", "change": "+8%"}
        ],
        "market": "Maharashtra APMC",
        "last_updated": datetime.now()
    }

@app.get("/api/analytics")
async def get_analytics(current_user: dict = Depends(get_current_user)):
    return {
        "total_predictions": current_user.get("predictions_count", 15),
        "accuracy_rate": current_user.get("accuracy_rate", "85%"),
        "models_used": 6,
        "success_rate": 92.5,
        "monthly_stats": {
            "predictions": 15,
            "successful": 14,
            "accuracy": "93%"
        }
    }

@app.get("/api/soil/health")
async def get_soil_health(current_user: dict = Depends(get_current_user)):
    return {
        "ph_level": 6.8,
        "nitrogen": "Medium",
        "phosphorus": "High", 
        "potassium": "Low",
        "organic_matter": "Good",
        "moisture": "Adequate",
        "recommendations": [
            "Add potassium-rich fertilizer",
            "Maintain current nitrogen levels",
            "Monitor soil moisture regularly"
        ],
        "health_score": 75,
        "last_tested": "2025-01-10"
    }

@app.get("/api/soil/recommendations")
async def get_soil_recommendations(current_user: dict = Depends(get_current_user)):
    return {
        "recommendations": [
            {
                "title": "Nitrogen Fertilizer Application",
                "category": "Nutrient Management",
                "priority": "high",
                "type": "fertilizer",
                "description": "Current nitrogen levels are below optimal range. Apply nitrogen-rich fertilizer to improve crop growth.",
                "details": [
                    "Apply 40-50 kg/ha of urea fertilizer",
                    "Split application into 2-3 doses",
                    "Apply during early morning or evening"
                ],
                "expectedOutcome": "Improved leaf color and plant vigor within 2-3 weeks",
                "cost": 2500,
                "timeframe": "1-2 weeks"
            },
            {
                "title": "Soil pH Adjustment",
                "category": "Soil Chemistry",
                "priority": "medium",
                "type": "ph_adjustment",
                "description": "Soil pH is slightly acidic. Consider lime application to optimize nutrient availability.",
                "details": [
                    "Apply agricultural lime at 200-300 kg/ha",
                    "Mix thoroughly with topsoil",
                    "Monitor pH levels after 4-6 weeks"
                ],
                "expectedOutcome": "Improved nutrient uptake and soil health",
                "cost": 1800,
                "timeframe": "2-3 weeks"
            },
            {
                "title": "Organic Matter Enhancement",
                "category": "Soil Health",
                "priority": "medium",
                "type": "organic_matter",
                "description": "Add organic compost to improve soil structure and water retention.",
                "details": [
                    "Apply 2-3 tons/ha of well-decomposed compost",
                    "Incorporate into soil before planting",
                    "Use farm yard manure or vermicompost"
                ],
                "expectedOutcome": "Better soil structure and water holding capacity",
                "cost": 3200,
                "timeframe": "3-4 weeks"
            }
        ]
    }

@app.get("/api/crop/yield")
async def get_crop_yield(current_user: dict = Depends(get_current_user)):
    return {
        "current_season": {
            "crop": "Rice",
            "expected_yield": 4.2,
            "area": 2.5,
            "growth_stage": "Flowering"
        },
        "historical_data": [
            {"year": 2024, "yield": 4.0, "crop": "Rice"},
            {"year": 2023, "yield": 3.8, "crop": "Rice"},
            {"year": 2022, "yield": 4.1, "crop": "Rice"}
        ],
        "predictions": {
            "next_harvest": "2025-04-15",
            "quality_grade": "A",
            "market_readiness": "85%"
        }
    }

@app.get("/api/pest/gallery")
async def get_pest_gallery(current_user: dict = Depends(get_current_user)):
    return {
        "gallery": [
            {"id": 1, "name": "Brown Plant Hopper", "image": "/images/pest1.jpg", "severity": "High"},
            {"id": 2, "name": "Leaf Folder", "image": "/images/pest2.jpg", "severity": "Medium"},
            {"id": 3, "name": "Stem Borer", "image": "/images/pest3.jpg", "severity": "Low"}
        ],
        "total_count": 3
    }

@app.get("/api/community/reports")
async def get_community_reports(current_user: dict = Depends(get_current_user)):
    return {
        "reports": [
            {"id": 1, "title": "Pest outbreak in Maharashtra", "location": "Pune", "severity": "High", "date": "2025-01-10"},
            {"id": 2, "title": "Drought conditions reported", "location": "Nashik", "severity": "Medium", "date": "2025-01-08"},
            {"id": 3, "title": "Good harvest season", "location": "Kolhapur", "severity": "Low", "date": "2025-01-05"}
        ],
        "total_count": 3
    }

@app.get("/api/weather/forecast")
async def get_weather_forecast(current_user: dict = Depends(get_current_user)):
    return {
        "location": current_user.get("region", "Maharashtra"),
        "forecast": [
            {"date": "2025-01-15", "temperature": 28, "humidity": 65, "rainfall": 0, "condition": "Sunny"},
            {"date": "2025-01-16", "temperature": 30, "humidity": 70, "rainfall": 5, "condition": "Partly Cloudy"},
            {"date": "2025-01-17", "temperature": 26, "humidity": 80, "rainfall": 15, "condition": "Rainy"}
        ],
        "alerts": ["High temperature expected tomorrow"]
    }

@app.post("/api/pest/detect")
async def detect_pest(file: bytes = None, current_user: dict = Depends(get_current_user)):
    # Simulate different pest detections based on random selection
    import random
    
    pest_types = [
        {
            "pest_type": "Brown Plant Hopper",
            "confidence": 0.89,
            "severity": "high",
            "affected_area": "12%",
            "treatment": "Apply Imidacloprid 17.8% SL",
            "dosage": "0.5ml per liter of water",
            "frequency": "Spray every 10 days",
            "conditions": ["High humidity (>70%)", "Warm temperature (25-30°C)", "Dense plant canopy"]
        },
        {
            "pest_type": "Aphids",
            "confidence": 0.92,
            "severity": "medium",
            "affected_area": "8%",
            "treatment": "Apply Neem oil spray",
            "dosage": "2ml per liter of water",
            "frequency": "Spray twice weekly",
            "conditions": ["Moderate humidity (50-70%)", "Temperature (20-25°C)", "New plant growth"]
        },
        {
            "pest_type": "Leaf Folder",
            "confidence": 0.85,
            "severity": "medium",
            "affected_area": "15%",
            "treatment": "Apply Chlorantraniliprole",
            "dosage": "0.4ml per liter of water",
            "frequency": "Apply once every 15 days",
            "conditions": ["High moisture", "Dense foliage", "Rainy season"]
        },
        {
            "pest_type": "Stem Borer",
            "confidence": 0.91,
            "severity": "high",
            "affected_area": "18%",
            "treatment": "Apply Cartap hydrochloride",
            "dosage": "1g per liter of water",
            "frequency": "Apply at tillering stage",
            "conditions": ["Standing water", "High nitrogen levels", "Dense planting"]
        }
    ]
    
    selected_pest = random.choice(pest_types)
    
    return {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "detection_result": {
            "pest_type": selected_pest["pest_type"],
            "confidence": selected_pest["confidence"],
            "severity": selected_pest["severity"],
            "affected_area": selected_pest["affected_area"]
        },
        "recommendations": {
            "treatment": selected_pest["treatment"],
            "dosage": selected_pest["dosage"],
            "frequency": selected_pest["frequency"],
            "precautions": ["Wear protective gear", "Apply during evening hours", "Avoid spraying during windy conditions"]
        },
        "conditions": selected_pest["conditions"],
        "alternatives": [
            {"name": "Whitefly", "confidence": 0.23},
            {"name": "Thrips", "confidence": 0.15}
        ],
        "image_analysis": {
            "image_quality": "Good",
            "detection_accuracy": "High",
            "processing_time": "2.3 seconds"
        },
        "created_at": datetime.now()
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
