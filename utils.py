import numpy as np
from sklearn.cluster import KMeans

# Initialize KMeans for clustering (4 clusters, same as training)
# This will be fitted with sample data to establish cluster centers
_kmeans = KMeans(n_clusters=4, random_state=42)
_kmeans_initialized = False

def initialize_kmeans_with_dummy_data():
    """Initialize KMeans with dummy cluster centers to enable predictions."""
    global _kmeans_initialized
    if _kmeans_initialized:
        return
    
    # Create 4 dummy points in 7-dimensional space (one for each cluster)
    # These represent rough centroids of the 4 customer segments
    dummy_centers = np.array([
        [0, 0, 0, 0, 0, 0, 0],           # Cluster 0
        [1, 1, 1, 1, 1, 1, -1],          # Cluster 1
        [-1, -1, -1, -1, -1, -1, 1],     # Cluster 2
        [0.5, -0.5, -0.5, -0.5, -0.5, -0.5, 1],  # Cluster 3
    ], dtype=np.float64)
    
    # Fit with dummy data to establish cluster centers
    _kmeans.fit(dummy_centers)
    _kmeans_initialized = True

def create_features(data):
    """
    Create features for model prediction.
    Matches the features the model was trained on.
    
    Args:
        data: CustomerData Pydantic model instance
        
    Returns:
        tuple of (all_features_with_cluster, derived_features_only)
        - all_features_with_cluster: np.array with shape (1, 28) for model prediction
        - derived_features_only: np.array with shape (1, 7) for scaler.transform()
    """
    # Convert to dict to easily access values
    customer_dict = data.dict()
    
    # RFM Features (derived)
    recency = customer_dict['Days_Since_Last_Purchase']
    frequency = customer_dict['Total_Purchases']
    monetary = customer_dict['Average_Order_Value'] * customer_dict['Total_Purchases']
    
    # Engagement Score (derived)
    engagement_score = (
        customer_dict['Login_Frequency'] +
        customer_dict['Session_Duration_Avg'] +
        customer_dict['Pages_Per_Session'] +
        customer_dict['Email_Open_Rate'] +
        customer_dict['Social_Media_Engagement_Score']
    )
    
    # Purchase Behavior Score (derived)
    purchase_behavior_score = (
        customer_dict['Total_Purchases'] +
        customer_dict['Wishlist_Items'] +
        (1 - customer_dict['Cart_Abandonment_Rate'])
    )
    
    # Value Score (derived)
    value_score = (
        customer_dict['Lifetime_Value'] +
        customer_dict['Average_Order_Value'] +
        customer_dict['Payment_Method_Diversity']
    )
    
    # Risk Score (derived)
    risk_score = (
        customer_dict['Days_Since_Last_Purchase'] +
        customer_dict['Cart_Abandonment_Rate'] +
        customer_dict['Returns_Rate'] +
        customer_dict['Customer_Service_Calls']
    )
    
    # The 7 derived features for clustering
    derived_only = np.array([[
        recency,
        frequency,
        monetary,
        engagement_score,
        purchase_behavior_score,
        value_score,
        risk_score,
    ]])
    
    # Predict cluster (0-3) using the derived features
    cluster = _kmeans.predict(derived_only)[0]
    
    # Build feature array in order matching training data
    # Original 20 features + 7 derived features + 1 cluster feature = 28 total
    all_features = np.array([[
        customer_dict['Age'],
        customer_dict['Membership_Years'],
        customer_dict['Login_Frequency'],
        customer_dict['Session_Duration_Avg'],
        customer_dict['Pages_Per_Session'],
        customer_dict['Cart_Abandonment_Rate'],
        customer_dict['Wishlist_Items'],
        customer_dict['Total_Purchases'],
        customer_dict['Average_Order_Value'],
        customer_dict['Days_Since_Last_Purchase'],
        customer_dict['Discount_Usage_Rate'],
        customer_dict['Returns_Rate'],
        customer_dict['Email_Open_Rate'],
        customer_dict['Customer_Service_Calls'],
        customer_dict['Product_Reviews_Written'],
        customer_dict['Social_Media_Engagement_Score'],
        customer_dict['Mobile_App_Usage'],
        customer_dict['Payment_Method_Diversity'],
        customer_dict['Lifetime_Value'],
        customer_dict['Credit_Balance'],
        # Derived features
        recency,
        frequency,
        monetary,
        engagement_score,
        purchase_behavior_score,
        value_score,
        risk_score,
        # Cluster feature (0-3)
        cluster,
    ]])
    
    return all_features, derived_only