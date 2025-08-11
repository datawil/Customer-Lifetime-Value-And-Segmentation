import io
import pandas as pd
from sqlalchemy import create_engine
import os

# Check if the function is being called by a Mage block
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

@data_loader
def load_data_from_file(*args, **kwargs):
    """
    Template for loading data from a file.
    This block reads the raw CSV data and uploads it to a PostgreSQL table.
    """
    filepath = os.path.join(os.getcwd(), 'data', 'online_retail_II.csv')
    
    # Define PostgreSQL connection details.
    # These environment variables are for local execution.
    # When running in Mage, it will use its own secure way to handle connections if configured.
    schema_name = 'raw_data'
    table_name = 'online_retail'
    
    # Use environment variables for connection details for security
    # In docker-compose, these are set for the postgres service
    user = 'admin'
    password = 'password'
    host = 'postgres' # Service name in docker-compose
    port = '5432'
    db = 'ltv_db'

    # Create the SQLAlchemy engine for connecting to PostgreSQL
    engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{db}')
    
    print(f"Connecting to database: {host}:{port}/{db}")

    # Define data types for specific columns to optimize memory usage
    # and prevent type inference errors.
    retail_dtypes = {
        'InvoiceNo': str,
        'StockCode': str,
        'Description': str,
        'Quantity': 'Int64', # Use nullable integer type
        'InvoiceDate': str,
        'Price': float,
        'Customer ID': 'Int64',
        'Country': str,
    }

    # Read the CSV file into a pandas DataFrame
    df = pd.read_csv(filepath, sep=',', dtype=retail_dtypes, encoding='ISO-8859-1')

    print(f"Successfully loaded {len(df)} rows from {filepath}")
    
    # Upload the DataFrame to the PostgreSQL table.
    # 'if_exists='replace'' will drop the table if it already exists and create a new one.
    # This makes the pipeline idempotent (rerunnable).
    df.to_sql(table_name, engine, schema=schema_name, if_exists='replace', index=False)

    print(f"Successfully uploaded data to {schema_name}.{table_name}")

    return df # Mage blocks can return data to be used by downstream blocks

@test
def test_output(output, *args) -> None:
    """
    Template code for testing the output of the block.
    """
    assert output is not None, 'The output is undefined'
    assert not output.empty, 'The DataFrame is empty'