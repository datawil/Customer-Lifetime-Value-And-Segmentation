# This decorator tells Mage that this is a dbt block.
from mage_ai.data_preparation.decorators import dbt_transformer

@dbt_transformer
def transform_dbt(data, *args, **kwargs):
    """
    This is a dbt transformer block.
    It executes all models in your dbt project.
    
    Args:
        data: The output from the upstream parent block (the data loader).
              We don't use it directly here, but its presence ensures this
              block runs only after the data has been loaded.
    """
    print("Triggering dbt run...")
    
    # The `dbt_cli_profile` argument tells dbt which profile to use from your profiles.yml
    # The `dbt_project_path` tells dbt where to find your dbt_project.yml
    # This will execute `dbt run` command.
    run_dbt(
        dbt_cli_profile='ltv_prediction_project', 
        dbt_project_path='dbt_project'
    )
    
    print("dbt run completed successfully.")
