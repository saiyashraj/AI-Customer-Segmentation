from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import joblib
import numpy as np
import logging
import os
from dotenv import load_dotenv
from schemas import CustomerData
from utils import create_features, initialize_kmeans_with_dummy_data

# Load environment variables
load_dotenv()

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration from environment
API_TITLE = os.getenv("API_TITLE", "AICIS Customer Intelligence API")
MODEL_PATH = os.getenv("MODEL_PATH", "model/churn_model.pkl")
SCALER_PATH = os.getenv("SCALER_PATH", "model/churn_scaler.pkl")
FRONTEND_PATH = os.getenv("FRONTEND_PATH", "static/AICIS_frontend.html")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# Load pre-trained model and scaler
try:
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    logger.info(f"Model and scaler loaded successfully from {MODEL_PATH} and {SCALER_PATH}")
except FileNotFoundError as e:
    logger.error(f"Model files not found: {e}")
    raise RuntimeError(f"Failed to load model files: {e}")
except Exception as e:
    logger.error(f"Error loading model files: {e}")
    raise RuntimeError(f"Unexpected error loading models: {e}")

# Initialize KMeans clustering for feature engineering
initialize_kmeans_with_dummy_data()
logger.info("KMeans clustering model initialized with 4 clusters")

app = FastAPI(title=API_TITLE)

# Restricted CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in ALLOWED_ORIGINS],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def home():
    """Serve frontend application"""
    try:
        return FileResponse(FRONTEND_PATH)
    except FileNotFoundError:
        logger.error(f"Frontend file not found at {FRONTEND_PATH}")
        raise HTTPException(status_code=500, detail="Frontend not available")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": ENVIRONMENT,
        "model_loaded": model is not None,
        "scaler_loaded": scaler is not None
    }

@app.post("/predict")
def predict(customer: CustomerData):
    """
    Predict customer churn and provide risk assessment with recommended actions.
    
    Args:
        customer: CustomerData with all required features
        
    Returns:
        Dictionary with prediction, probability, risk level, and recommended action
    """
    try:
        # Validate input data ranges
        validation_errors = validate_customer_data(customer)
        if validation_errors:
            logger.warning(f"Invalid input data: {validation_errors}")
            raise HTTPException(status_code=422, detail=f"Invalid input: {', '.join(validation_errors)}")
        
        # Create features - returns (all_features_with_cluster, derived_only)
        features, derived_features = create_features(customer)
        
        # The scaler was only trained on the 7 derived features
        scaled_derived = scaler.transform(derived_features)
        
        # Reconstruct full feature array: original unscaled (20) + scaled derived (7) + cluster (1)
        # The cluster is already in features[:, 27] from create_features
        full_scaled_features = np.concatenate([
            features[:, :20],      # Original 20 features (unscaled)
            scaled_derived,        # 7 scaled derived features
            features[:, 27:28]     # 1 cluster feature
        ], axis=1)
        
        # Predict using the full 28 features
        churn = model.predict(full_scaled_features)[0]
        probability = model.predict_proba(full_scaled_features)[0][1]
        
        logger.info(f"Prediction made: churn={churn}, probability={probability:.2f}")

        # Determine risk level
        if probability > 0.7:
            risk = "High Risk"
        elif probability > 0.4:
            risk = "Medium Risk"
        else:
            risk = "Low Risk"

        # Recommend action based on risk
        if risk == "High Risk":
            action = "Immediate retention: Offer discount + support"
        elif risk == "Medium Risk":
            action = "Engagement campaign: Emails & offers"
        else:
            action = "Maintain relationship"

        return {
            "churn_prediction": int(churn),
            "churn_probability": float(probability),
            "risk_level": risk,
            "recommended_action": action
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Prediction failed. Please try again.")

def validate_customer_data(customer: CustomerData) -> list:
    """
    Validate customer data is within expected ranges.
    
    Args:
        customer: CustomerData instance to validate
        
    Returns:
        List of validation error messages (empty if valid)
    """
    errors = []
    
    # Validate age (typically 18-100)
    if not 18 <= customer.Age <= 100:
        errors.append("Age must be between 18 and 100")
    
    # Validate rates (0-1 or 0-100 depending on scale)
    rate_fields = [
        ("Cart_Abandonment_Rate", customer.Cart_Abandonment_Rate),
        ("Discount_Usage_Rate", customer.Discount_Usage_Rate),
        ("Returns_Rate", customer.Returns_Rate),
        ("Email_Open_Rate", customer.Email_Open_Rate),
    ]
    
    for field_name, value in rate_fields:
        if not 0 <= value <= 1:
            errors.append(f"{field_name} must be between 0 and 1")
    
    # Validate non-negative fields
    non_negative_fields = [
        ("Login_Frequency", customer.Login_Frequency),
        ("Session_Duration_Avg", customer.Session_Duration_Avg),
        ("Pages_Per_Session", customer.Pages_Per_Session),
        ("Total_Purchases", customer.Total_Purchases),
        ("Average_Order_Value", customer.Average_Order_Value),
        ("Days_Since_Last_Purchase", customer.Days_Since_Last_Purchase),
        ("Customer_Service_Calls", customer.Customer_Service_Calls),
        ("Product_Reviews_Written", customer.Product_Reviews_Written),
        ("Social_Media_Engagement_Score", customer.Social_Media_Engagement_Score),
        ("Mobile_App_Usage", customer.Mobile_App_Usage),
        ("Payment_Method_Diversity", customer.Payment_Method_Diversity),
        ("Lifetime_Value", customer.Lifetime_Value),
    ]
    
    for field_name, value in non_negative_fields:
        if value < 0:
            errors.append(f"{field_name} must be non-negative")
    
    return errors

if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting AICIS API in {ENVIRONMENT} mode")
    uvicorn.run(app, host="0.0.0.0", port=8000)