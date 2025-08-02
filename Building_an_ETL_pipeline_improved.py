"""
ETL Pipeline for User Analytics Data Processing

This module contains an Apache Airflow DAG that extracts, transforms, and loads
user analytics data from ClickHouse database. The pipeline processes user actions
and messages, aggregates them by different dimensions (gender, age, OS), and
loads the results back to ClickHouse for further analysis.

Author: Алексей Полозов
Date: 2025
"""

import os
from datetime import datetime, timedelta
from typing import Dict, Any

import pandas as pd
import pandahouse as ph
from airflow.decorators import dag, task
from airflow.operators.python import get_current_context
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database connections configuration
def get_connections() -> Dict[str, Dict[str, Any]]:
    """Get database connection configurations."""
    return {
        'production': {
            'host': os.getenv('CLICKHOUSE_HOST', 'https://clickhouse.lab.karpov.courses'),
            'database': os.getenv('CLICKHOUSE_DATABASE', 'simulator_20250620'),
            'user': os.getenv('CLICKHOUSE_USER', 'student'),
            'password': os.getenv('CLICKHOUSE_PASSWORD', 'dpo_python_2020')
        },
        'test': {
            'host': os.getenv('CLICKHOUSE_TEST_HOST', 'https://clickhouse.lab.karpov.courses'),
            'database': os.getenv('CLICKHOUSE_TEST_DATABASE', 'test'),
            'user': os.getenv('CLICKHOUSE_TEST_USER', 'student-rw'),
            'password': os.getenv('CLICKHOUSE_TEST_PASSWORD', '656e2b0c9c')
        }
    }

# Create target table if not exists
def create_target_table():
    """Create the target table in ClickHouse if it doesn't exist."""
    connections = get_connections()
    query = '''
        CREATE TABLE IF NOT EXISTS test.aleksej_polozov_bel8894_final_table (
            event_date Date,
            dimension String,
            dimension_value String,
            views UInt64,
            likes UInt64,
            messages_received UInt64,
            messages_sent UInt64,
            users_received UInt64,
            users_sent UInt64
        ) ENGINE = MergeTree()
        ORDER BY (event_date, dimension, dimension_value)
    '''
    try:
        ph.execute(query, connection=connections['test'])
        print("Target table created successfully or already exists")
    except Exception as e:
        print(f"Error creating table: {e}")

# Create table on module import
create_target_table()

# DAG configuration
default_args = {
    'owner': os.getenv('DAG_OWNER', 'aleksej-polozov-bel8894'),
    'depends_on_past': False,
    'start_date': datetime(2025, 7, 20),
    'retries': int(os.getenv('DAG_RETRIES', '2')),
    'retry_delay': timedelta(minutes=int(os.getenv('DAG_RETRY_DELAY', '5'))),
    'email_on_failure': False,
    'email_on_retry': False,
}

@dag(
    dag_id='aleksej_polozov_bel8894_my_dag',
    default_args=default_args,
    schedule_interval=os.getenv('DAG_SCHEDULE_INTERVAL', '@daily'),
    catchup=False,
    tags=['etl', 'analytics', 'clickhouse']
)
def dag_sim_example():
    """Main ETL DAG for user analytics data processing."""
    
    @task()
    def get_actions() -> pd.DataFrame:
        """
        Extract user actions data (views and likes) from feed_actions table.
        
        Returns:
            pd.DataFrame: DataFrame with user_id, views, and likes columns
        """
        connections = get_connections()
        query = """
            SELECT
                user_id,
                sum(action = 'view') AS views,
                sum(action = 'like') AS likes
            FROM simulator_20250620.feed_actions
            WHERE toDate(time) = yesterday()
            GROUP BY user_id
        """
        
        try:
            df_feed_actions = ph.read_clickhouse(
                query=query, connection=connections['production']
            )
            print(f"Extracted {len(df_feed_actions)} user action records")
            return df_feed_actions
        except Exception as e:
            print(f"Error extracting actions data: {e}")
            raise

    @task()
    def get_messages() -> pd.DataFrame:
        """
        Extract user messages data from message_actions table.
        
        Returns:
            pd.DataFrame: DataFrame with message statistics per user
        """
        connections = get_connections()
        query = """
            WITH all_users AS (
                SELECT DISTINCT user_id
                FROM (
                    SELECT user_id 
                    FROM simulator_20250620.message_actions 
                    WHERE toDate(time) = yesterday()
                    UNION ALL
                    SELECT receiver_id 
                    FROM simulator_20250620.message_actions 
                    WHERE toDate(time) = yesterday()
                ) AS users
            ),
            sent AS (
                SELECT
                    user_id,
                    count(*) AS messages_sent,
                    count(DISTINCT receiver_id) AS users_sent
                FROM simulator_20250620.message_actions
                WHERE toDate(time) = yesterday()
                GROUP BY user_id
            ),
            received AS (
                SELECT
                    receiver_id AS user_id,
                    count(*) AS messages_received,
                    count(DISTINCT user_id) AS users_received
                FROM simulator_20250620.message_actions
                WHERE toDate(time) = yesterday()
                GROUP BY receiver_id
            )
            SELECT
                u.user_id AS user_id,
                COALESCE(s.messages_sent, 0) AS messages_sent,
                COALESCE(s.users_sent, 0) AS users_sent,
                COALESCE(r.messages_received, 0) AS messages_received,
                COALESCE(r.users_received, 0) AS users_received
            FROM all_users u
            LEFT JOIN sent s ON u.user_id = s.user_id
            LEFT JOIN received r ON u.user_id = r.user_id
        """
        
        try:
            df_message_actions = ph.read_clickhouse(
                query=query, connection=connections['production']
            )
            print(f"Extracted {len(df_message_actions)} user message records")
            return df_message_actions
        except Exception as e:
            print(f"Error extracting messages data: {e}")
            raise

    @task()
    def merge_data(df_feed_actions: pd.DataFrame, df_message_actions: pd.DataFrame) -> pd.DataFrame:
        """
        Merge user actions and messages data with user information.
        
        Args:
            df_feed_actions: DataFrame with user actions data
            df_message_actions: DataFrame with user messages data
            
        Returns:
            pd.DataFrame: Merged DataFrame with all user data
        """
        connections = get_connections()
        user_info_query = """
            SELECT DISTINCT user_id, event_date, gender, age, os
            FROM (
                SELECT user_id, toDate(time) AS event_date, gender, age, os
                FROM simulator_20250620.message_actions 
                WHERE toDate(time) = yesterday()
                UNION ALL
                SELECT user_id, toDate(time) AS event_date, gender, age, os 
                FROM simulator_20250620.feed_actions 
                WHERE toDate(time) = yesterday()
            ) AS users_1
        """
        
        try:
            users_df = ph.read_clickhouse(
                query=user_info_query, connection=connections['production']
            )
            
            # Merge all three dataframes
            merged_df = (
                users_df
                .merge(df_feed_actions, on='user_id', how='left')
                .merge(df_message_actions, on='user_id', how='left')
                .fillna(0)
            )
            
            print(f"Merged data: {len(merged_df)} records")
            return merged_df
        except Exception as e:
            print(f"Error merging data: {e}")
            raise

    @task
    def transform_gender(merged_df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data aggregated by gender dimension.
        
        Args:
            merged_df: Merged user data DataFrame
            
        Returns:
            pd.DataFrame: DataFrame aggregated by gender
        """
        try:
            merged_df_gender = (
                merged_df.groupby(['event_date', 'gender'])
                .agg({
                    'views': 'sum',
                    'likes': 'sum',
                    'messages_sent': 'sum',
                    'users_sent': 'sum',
                    'messages_received': 'sum',
                    'users_received': 'sum'
                })
                .reset_index()
                .rename(columns={'gender': 'dimension_value'})
            )
            
            merged_df_gender['dimension_value'] = merged_df_gender['dimension_value'].astype(str)
            merged_df_gender.insert(1, 'dimension', 'gender')
            
            print(f"Transformed gender data: {len(merged_df_gender)} records")
            return merged_df_gender
        except Exception as e:
            print(f"Error transforming gender data: {e}")
            raise

    @task
    def transform_age(merged_df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data aggregated by age dimension.
        
        Args:
            merged_df: Merged user data DataFrame
            
        Returns:
            pd.DataFrame: DataFrame aggregated by age
        """
        try:
            merged_df_age = (
                merged_df.groupby(['event_date', 'age'])
                .agg({
                    'views': 'sum',
                    'likes': 'sum',
                    'messages_sent': 'sum',
                    'users_sent': 'sum',
                    'messages_received': 'sum',
                    'users_received': 'sum'
                })
                .reset_index()
                .rename(columns={'age': 'dimension_value'})
            )
            
            merged_df_age['dimension_value'] = merged_df_age['dimension_value'].astype(str)
            merged_df_age.insert(1, 'dimension', 'age')
            
            print(f"Transformed age data: {len(merged_df_age)} records")
            return merged_df_age
        except Exception as e:
            print(f"Error transforming age data: {e}")
            raise

    @task
    def transform_os(merged_df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data aggregated by operating system dimension.
        
        Args:
            merged_df: Merged user data DataFrame
            
        Returns:
            pd.DataFrame: DataFrame aggregated by OS
        """
        try:
            merged_df_os = (
                merged_df.groupby(['event_date', 'os'])
                .agg({
                    'views': 'sum',
                    'likes': 'sum',
                    'messages_sent': 'sum',
                    'users_sent': 'sum',
                    'messages_received': 'sum',
                    'users_received': 'sum'
                })
                .reset_index()
                .rename(columns={'os': 'dimension_value'})
            )
            
            merged_df_os['dimension_value'] = merged_df_os['dimension_value'].astype(str)
            merged_df_os.insert(1, 'dimension', 'os')
            
            print(f"Transformed OS data: {len(merged_df_os)} records")
            return merged_df_os
        except Exception as e:
            print(f"Error transforming OS data: {e}")
            raise

    @task
    def load_to_ch(merged_df_gender: pd.DataFrame, 
                   merged_df_age: pd.DataFrame, 
                   merged_df_os: pd.DataFrame) -> str:
        """
        Load transformed data to ClickHouse.
        
        Args:
            merged_df_gender: Gender aggregated data
            merged_df_age: Age aggregated data
            merged_df_os: OS aggregated data
            
        Returns:
            str: Success message
        """
        connections = get_connections()
        table_name = 'aleksej_polozov_bel8894_final_table'
        
        try:
            # Concatenate all transformed data
            all_df = pd.concat([merged_df_gender, merged_df_age, merged_df_os], 
                              ignore_index=True)
            
            # Ensure correct data types
            all_df = all_df.astype({
                'views': 'uint64',
                'likes': 'uint64',
                'messages_sent': 'uint64',
                'users_sent': 'uint64',
                'messages_received': 'uint64',
                'users_received': 'uint64'
            })
            
            # Load data to ClickHouse
            ph.to_clickhouse(
                df=all_df,
                table=table_name,
                index=False,
                connection=connections['test']
            )
            
            print(f"Successfully loaded {len(all_df)} records to {table_name}")
            return f"Данные загружены в таблицу {table_name}"
        except Exception as e:
            print(f"Error loading data to ClickHouse: {e}")
            raise

    # Define task dependencies
    df_feed_actions = get_actions()
    df_message_actions = get_messages()
    
    merged_df = merge_data(df_feed_actions, df_message_actions)
    
    merged_df_gender = transform_gender(merged_df)
    merged_df_age = transform_age(merged_df)
    merged_df_os = transform_os(merged_df)
    
    load_task = load_to_ch(merged_df_gender, merged_df_age, merged_df_os)
    
    # Set task dependencies
    [df_feed_actions, df_message_actions] >> merged_df >> [
        merged_df_gender, merged_df_age, merged_df_os
    ] >> load_task


# Create DAG instance
dag = dag_sim_example()

if __name__ == "__main__":
    # This allows running the script directly for testing
    print("ETL Pipeline DAG created successfully") 