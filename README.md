# AICIS — AI Customer Intelligence System

A production-grade API for predicting e-commerce customer churn and providing intelligent retention strategies.

## Features

- ✅ **Churn Prediction**: ML model predicts customer churn probability
- ✅ **Risk Assessment**: Categorizes customers as High/Medium/Low risk
- ✅ **Actionable Recommendations**: Provides retention strategies per risk level
- ✅ **Error Handling**: Comprehensive logging and error recovery
- ✅ **Input Validation**: Range-based validation for all customer features
- ✅ **Security**: CORS restricted, input sanitization, rate-limiting ready
- ✅ **Health Checks**: Built-in health monitoring endpoint
- ✅ **Environment Configuration**: `.env` support for deployment flexibility

## Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Clone/navigate to project**
   ```bash
   cd c:\Users\itzsa\Projects\AI\ Customers\ Inteligence\ Systems
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   # Copy .env.example to .env and adjust as needed
   copy .env.example .env
   ```

5. **Start the API**
   ```bash
   python AICIS.py
   ```
   
   Or with uvicorn directly:
   ```bash
   uvicorn AICIS:app --reload
   ```

   API will be available at `http://localhost:8000`

## API Documentation

### Endpoints

#### **GET** `/`
Serves the frontend HTML dashboard.

#### **GET** `/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "environment": "development",
  "model_loaded": true,
  "scaler_loaded": true
}
```

#### **POST** `/predict`
Predicts customer churn and returns risk assessment.

**Request Body:**
```json
{
  "Age": 35.0,
  "Login_Frequency": 15.0,
  "Session_Duration_Avg": 1250.0,
  "Pages_Per_Session": 8.5,
  "Cart_Abandonment_Rate": 0.25,
  "Total_Purchases": 12.0,
  "Average_Order_Value": 85.50,
  "Days_Since_Last_Purchase": 30.0,
  "Discount_Usage_Rate": 0.4,
  "Returns_Rate": 0.08,
  "Email_Open_Rate": 0.65,
  "Customer_Service_Calls": 2.0,
  "Product_Reviews_Written": 3.0,
  "Social_Media_Engagement_Score": 18.5,
  "Mobile_App_Usage": 0.7,
  "Payment_Method_Diversity": 2.0,
  "Lifetime_Value": 1850.00
}
```

**Response:**
```json
{
  "churn_prediction": 0,
  "churn_probability": 0.35,
  "risk_level": "Low Risk",
  "recommended_action": "Maintain relationship"
}
```

**Risk Levels & Actions:**
| Risk Level | Probability | Recommended Action |
|-----------|-------------|-------------------|
| High Risk | > 0.7 | Immediate retention: Offer discount + support |
| Medium Risk | 0.4-0.7 | Engagement campaign: Emails & offers |
| Low Risk | < 0.4 | Maintain relationship |

## Input Field Validation

All fields are validated before prediction:

- **Age**: 18-100
- **Rates** (Cart_Abandonment, Discount_Usage, Returns, Email_Open): 0-1
- **All other numeric fields**: ≥ 0

Invalid input returns a 422 status with detailed error messages.

## Configuration

Create a `.env` file from `.env.example`:

```env
# API Configuration
API_TITLE=AICIS Customer Intelligence API
ENVIRONMENT=production

# CORS - Restrict to your domain(s)
ALLOWED_ORIGINS=https://your-domain.com,http://localhost:3000

# Model paths (relative to project root)
MODEL_PATH=model/churn_model.pkl
SCALER_PATH=model/churn_scaler.pkl
FRONTEND_PATH=static/AICIS_frontend.html

# Logging
LOG_LEVEL=INFO

# Security
ENABLE_RATE_LIMITING=true
MAX_REQUESTS_PER_MINUTE=60
```

## Project Structure

```
AICIS/
├── AICIS.py              # Main API application
├── schemas.py            # Pydantic models & validation
├── utils.py              # Feature engineering
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── README.md             # This file
├── model/
│   ├── churn_model.pkl   # Trained ML model
│   └── churn_scaler.pkl  # Feature scaler
├── static/
│   └── AICIS_frontend.html # Frontend dashboard
└── ecommerce_customer_churn_dataset.csv  # Training data (reference)
```

## Deployment

### Production Checklist

- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Restrict `ALLOWED_ORIGINS` to your domain(s)
- [ ] Use HTTPS in production
- [ ] Set `LOG_LEVEL=WARNING` or higher
- [ ] Enable rate limiting
- [ ] Run behind a reverse proxy (nginx/Apache)
- [ ] Configure log rotation
- [ ] Set up monitoring/alerting

### Recommended Deployment Methods

**Option 1: Docker** (Recommended)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "AICIS:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Option 2: Gunicorn** (Production Server)
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker AICIS:app --bind 0.0.0.0:8000
```

**Option 3: PM2** (Node Process Manager Alternative)
```bash
npm install -g pm2
pm2 start "python AICIS.py" --name "aicis-api" --watch
```

## Logging

All operations are logged to console with timestamps. Check logs for:
- Model loading status on startup
- Prediction attempts and results
- Input validation errors
- Any exceptions

Example:
```
2024-06-08 14:22:34,123 - __main__ - INFO - Model and scaler loaded successfully
2024-06-08 14:22:41,456 - __main__ - INFO - Prediction made: churn=0, probability=0.35
```

## Error Handling

- **404 Frontend Not Found**: Check `FRONTEND_PATH` in `.env`
- **500 Model Load Failed**: Verify `model/churn_model.pkl` and `model/churn_scaler.pkl` exist
- **422 Invalid Input**: Check field values match validation ranges
- **500 Prediction Failed**: Check logs for details

## Monitoring & Health Checks

Monitor with periodic calls to `/health`:

```bash
curl http://localhost:8000/health
```

Use for:
- Load balancer health checks
- Uptime monitoring services
- Automated alerts if status ≠ "healthy"

## Security Notes

⚠️ **Before Production:**
1. Never expose `allow_origins=["*"]` in production
2. Use HTTPS only
3. Implement authentication for sensitive predictions
4. Add rate limiting (template provided)
5. Sanitize/validate all inputs (implemented)
6. Never commit `.env` files with real secrets
7. Rotate/hash any API keys

## Troubleshooting

### Issue: Port 8000 already in use
```bash
uvicorn AICIS:app --port 8001
```

### Issue: Module not found errors
```bash
pip install -r requirements.txt
# Or manually:
pip install fastapi uvicorn pydantic joblib numpy python-dotenv
```

### Issue: Model file not found
- Ensure `model/churn_model.pkl` and `model/churn_scaler.pkl` exist
- Update `MODEL_PATH` and `SCALER_PATH` in `.env` if files are elsewhere

### Issue: CORS errors in frontend
- Update `ALLOWED_ORIGINS` in `.env` to include your frontend domain
- Restart the API after changing `.env`

## Testing

Test the `/predict` endpoint:

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "Age": 35,
    "Login_Frequency": 15,
    "Session_Duration_Avg": 1250,
    "Pages_Per_Session": 8.5,
    "Cart_Abandonment_Rate": 0.25,
    "Total_Purchases": 12,
    "Average_Order_Value": 85.5,
    "Days_Since_Last_Purchase": 30,
    "Discount_Usage_Rate": 0.4,
    "Returns_Rate": 0.08,
    "Email_Open_Rate": 0.65,
    "Customer_Service_Calls": 2,
    "Product_Reviews_Written": 3,
    "Social_Media_Engagement_Score": 18.5,
    "Mobile_App_Usage": 0.7,
    "Payment_Method_Diversity": 2,
    "Lifetime_Value": 1850
  }'
```

## License

Internal use only.

## Support

For issues or questions, check logs first:
- Look in console output for error messages
- Check `.env` configuration is correct
- Verify all required files exist

---

**Last Updated:** June 8, 2026  
**Version:** 1.0.0
