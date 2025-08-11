import pandas as pd
from sqlalchemy import create_engine
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import numpy as np

# Check if the function is being called by a Mage block
if 'custom' not in globals():
    from mage_ai.data_preparation.decorators import custom
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@custom
def transform_custom(*args, **kwargs):
    """
    This custom block performs the machine learning tasks:
    1. Loads the clean customer data from the 'analytics' schema.
    2. Performs K-Means clustering for RFM segmentation.
    3. Trains an XGBoost model to predict Customer Lifetime Value (LTV).
    4. Saves the enriched customer data back to PostgreSQL.
    """
    # --- 1. CONNECT AND LOAD DATA ---
    # Define PostgreSQL connection details
    user = 'admin'
    password = 'password'
    host = 'postgres'
    port = '5432'
    db = 'ltv_db'
    
    # Create the SQLAlchemy engine
    engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{db}')
    
    # The table created by our dbt model in the 'analytics' schema
    source_table = 'customers'
    source_schema = 'analytics'
    
    print(f"Loading data from {source_schema}.{source_table}...")
    
    # Read the data into a pandas DataFrame
    df = pd.read_sql(f'SELECT * FROM {source_schema}.{source_table}', engine)
    
    # The 'recency' column is a time interval. We need to convert it to total days (a number).
    df['recency'] = df['recency'].dt.days
    
    print(f"Successfully loaded {len(df)} customers.")

    # --- 2. RFM SEGMENTATION (CLUSTERING) ---
    print("Performing RFM segmentation using K-Means clustering...")
    
    # Select the RFM features for clustering
    rfm_features = df[['recency', 'frequency', 'monetary']]
    
    # Scale the features for K-Means, as it's distance-based
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm_features)
    
    # Initialize and train the K-Means model. We'll create 4 segments.
    kmeans = KMeans(n_clusters=4, init='k-means++', random_state=42, n_init=10)
    kmeans.fit(rfm_scaled)
    
    # Assign the cluster labels back to the DataFrame
    df['cluster'] = kmeans.labels_
    
    # Map cluster labels to meaningful segment names
    # We analyze the centroids to understand the characteristics of each cluster
    centroids = scaler.inverse_transform(kmeans.cluster_centers_)
    # Order clusters by monetary value (descending) to create a ranking
    ordered_clusters = np.argsort(centroids[:, 2])[::-1]
    
    segment_map = {
        ordered_clusters[0]: 'Champions',      # High F, High M, Low R
        ordered_clusters[1]: 'Loyal Customers',# High F, Mid M, Mid R
        ordered_clusters[2]: 'At-Risk',        # Low F, Low M, High R
        ordered_clusters[3]: 'New Customers'   # Low F, Low M, Low R
    }
    df['segment'] = df['cluster'].map(segment_map)
    
    print("Segmentation complete. Segments created:", df['segment'].value_counts().to_dict())

    # --- 3. LTV PREDICTION (REGRESSION) ---
    print("Training LTV prediction model using XGBoost...")
    
    # For this project, we'll define LTV as the 'monetary' value itself.
    # In a real-world scenario, LTV would be predicted over a future time horizon.
    # Here, we are essentially predicting how much a customer will spend based on their RFM.
    X = df[['recency', 'frequency']] # Features
    y = df['monetary']               # Target (LTV)
    
    # Initialize and train the XGBoost Regressor model
    xgb_reg = xgb.XGBRegressor(objective='reg:squarederror',
                               n_estimators=100,
                               learning_rate=0.1,
                               max_depth=5,
                               random_state=42)
    xgb_reg.fit(X, y)
    
    # Make predictions
    df['predicted_ltv'] = xgb_reg.predict(X)
    
    # Ensure predicted LTV is not negative
    df['predicted_ltv'] = df['predicted_ltv'].apply(lambda x: max(0, x))
    
    print("LTV prediction model trained and predictions generated.")

    # --- 4. SAVE RESULTS ---
    # Select the final columns to be saved
    final_df = df[['customer_id', 'recency', 'frequency', 'monetary', 'segment', 'predicted_ltv']]
    
    # Define the destination table for our enriched data
    dest_table = 'customer_predictions'
    dest_schema = 'analytics'
    
    print(f"Saving enriched data to {dest_schema}.{dest_table}...")
    
    # Save the final DataFrame to a new table in the 'analytics' schema
    final_df.to_sql(dest_table, engine, schema=dest_schema, if_exists='replace', index=False)
    
    print("Pipeline complete. Enriched customer data is ready for visualization.")
    
    return final_df


@test
def test_output(output, *args) -> None:
    """
    Test the output of the block.
    """
    assert output is not None, 'The output is undefined'
    assert 'segment' in output.columns, "Output DataFrame must contain a 'segment' column"
    assert 'predicted_ltv' in output.columns, "Output DataFrame must contain a 'predicted_ltv' column"
    assert not output.empty, 'The output DataFrame is empty'

