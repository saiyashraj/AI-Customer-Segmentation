from pydantic import BaseModel, Field
from typing import Optional

class CustomerData(BaseModel):
    """Customer data schema for churn prediction - matches model training features"""
    # Demographic & Behavioral
    Age: float = Field(..., ge=18, le=100, description="Customer age (18-100)")
    Membership_Years: Optional[float] = Field(default=1.0, ge=0, description="Years as member")
    
    # Engagement & Activity
    Login_Frequency: float = Field(..., ge=0, description="Login frequency")
    Session_Duration_Avg: float = Field(..., ge=0, description="Average session duration (seconds)")
    Pages_Per_Session: float = Field(..., ge=0, description="Pages per session")
    
    # Purchase Behavior
    Cart_Abandonment_Rate: float = Field(..., ge=0, le=1, description="Cart abandonment rate (0-1)")
    Wishlist_Items: Optional[float] = Field(default=0.0, ge=0, description="Items in wishlist")
    Total_Purchases: float = Field(..., ge=0, description="Total purchases (non-negative)")
    Average_Order_Value: float = Field(..., ge=0, description="Average order value")
    Days_Since_Last_Purchase: float = Field(..., ge=0, description="Days since last purchase")
    
    # Discount & Returns
    Discount_Usage_Rate: float = Field(..., ge=0, le=1, description="Discount usage rate (0-1)")
    Returns_Rate: float = Field(..., ge=0, le=1, description="Returns rate (0-1)")
    
    # Email & Social
    Email_Open_Rate: float = Field(..., ge=0, le=1, description="Email open rate (0-1)")
    
    # Customer Service
    Customer_Service_Calls: float = Field(..., ge=0, description="Customer service calls")
    
    # Content & Reviews
    Product_Reviews_Written: float = Field(..., ge=0, description="Product reviews written")
    
    # Social & Mobile
    Social_Media_Engagement_Score: float = Field(..., ge=0, description="Social media engagement score")
    Mobile_App_Usage: float = Field(..., ge=0, description="Mobile app usage")
    
    # Payment & Value
    Payment_Method_Diversity: float = Field(..., ge=0, description="Payment method diversity")
    Lifetime_Value: float = Field(..., ge=0, description="Customer lifetime value")
    Credit_Balance: Optional[float] = Field(default=0.0, ge=0, description="Credit balance")
    