from datetime import datetime, timedelta
import pandas as pd
from io import StringIO
import requests
import pandahouse as ph

from airflow.decorators import dag, task
from airflow.operators.python import get_current_context


# Подключения
connection = {
    'host': 'https://clickhouse.lab.karpov.courses',
    'database': 'simulator_20250620',
    'user': 'student',
    'password': 'dpo_python_2020'
}

connection_test = {
    'host': 'https://clickhouse.lab.karpov.courses',
    'database': 'test',
    'user': 'student-rw',
    'password': '656e2b0c9c'
}

# СОЗДАЕМ ТАБЛИЦУ В CLICKHOUSE с полями которые нужны и если такая таблица
query_test = '''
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
ph.execute(query_test, connection=connection_test)


default_args = {
    'owner': 'aleksej-polozov-bel8894',
    'depends_on_past': False,
    'start_date': datetime(2025, 7, 20),
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# Интервал запуска DAG
schedule_interval = '0 23 * * *'


@dag(dag_id='aleksej_polozov_bel8894_my_dag', default_args=default_args, schedule_interval='@daily', catchup=False)
def dag_sim_example():

    @task()
    def get_actions():
        query_1 = """SELECT
                        user_id,
                        sum(action = 'view') AS views,
                        sum(action = 'like') AS likes
                   FROM simulator_20250620.feed_actions
                   WHERE toDate(time) = yesterday()
                   GROUP BY user_id
                   """

        df_feed_actions = ph.read_clickhouse(
            query=query_1, connection=connection)
        return df_feed_actions

    @task()
    def get_messages():
        query_2 = """WITH all_users AS (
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
                LEFT JOIN received r ON u.user_id = r.user_id"""

        df_message_actions = ph.read_clickhouse(
            query=query_2, connection=connection)
        return df_message_actions

    @task()
    def merge_data(df_feed_actions, df_message_actions):
        user_info_query = """SELECT DISTINCT user_id, event_date, gender, age, os
                             FROM (
                                    SELECT user_id, toDate(time) AS event_date, gender, age, os
                                    FROM simulator_20250620.message_actions 
                                    WHERE toDate(time) = yesterday()
                                    UNION ALL
                                    SELECT user_id, toDate(time) AS event_date, gender, age, os 
                                    FROM simulator_20250620.feed_actions 
                                    WHERE toDate(time) = yesterday()
                                  ) AS users_1"""

        users_df = ph.read_clickhouse(
            query=user_info_query, connection=connection)

        # Объединяем все три таблицы
        merged_df = (
            users_df
            .merge(df_feed_actions, on='user_id', how='left')
            .merge(df_message_actions, on='user_id', how='left')
            .fillna(0)
        )

        return merged_df

    @task
    def transform_gender(merged_df):
        merged_df_gender = merged_df.groupby(['event_date', 'gender']) \
                                    .agg({'views': 'sum',
                                          'likes': 'sum',
                                          'messages_sent': 'sum',
                                          'users_sent': 'sum',
                                          'messages_received': 'sum',
                                          'users_received': 'sum'}) \
                                    .reset_index() \
                                    .rename(columns={'gender': 'dimension_value'})
        merged_df_gender['dimension_value'] = merged_df_gender['dimension_value'].astype(
            str)
        merged_df_gender.insert(1, 'dimension', 'gender')
        return merged_df_gender

    @task
    def transform_age(merged_df):
        merged_df_age = merged_df.groupby(['event_date', 'age']) \
            .agg({'views': 'sum',
                  'likes': 'sum',
                  'messages_sent': 'sum',
                  'users_sent': 'sum',
                  'messages_received': 'sum',
                  'users_received': 'sum'}) \
            .reset_index() \
            .rename(columns={'age': 'dimension_value'})
        merged_df_age['dimension_value'] = merged_df_age['dimension_value'].astype(
            str)
        merged_df_age.insert(1, 'dimension', 'age')
        return merged_df_age

    @task
    def transform_os(merged_df):
        merged_df_os = merged_df.groupby(['event_date', 'os']) \
            .agg({'views': 'sum',
                  'likes': 'sum',
                  'messages_sent': 'sum',
                  'users_sent': 'sum',
                  'messages_received': 'sum',
                  'users_received': 'sum'}) \
            .reset_index() \
            .rename(columns={'os': 'dimension_value'})
        merged_df_os['dimension_value'] = merged_df_os['dimension_value'].astype(
            str)
        merged_df_os.insert(1, 'dimension', 'os')
        return merged_df_os

    @task
    def load_to_ch(merged_df_gender, merged_df_age, merged_df_os):

        all_df = pd.concat([merged_df_gender, merged_df_age,
                           merged_df_os], ignore_index=True)

        all_df = all_df.astype({'views': 'uint64', 'likes': 'uint64', 'messages_sent': 'uint64',
                               'users_sent': 'uint64', 'messages_received': 'uint64', 'users_received': 'uint64'})

        # Имя таблицы для загрузки
        table_name = 'aleksej_polozov_bel8894_final_table'

        # Записываем данные
        # функция работает путём конкатенации
        # т.е. она просто присоединит новые данные к низу таблички
        ph.to_clickhouse(df=all_df, table=table_name,
                         index=False, connection=connection_test)

        return f"Данные загружены в таблицу {table_name}"

    df_feed_actions = get_actions()
    df_message_actions = get_messages()

    merged_df = merge_data(df_feed_actions, df_message_actions)

    merged_df_gender = transform_gender(merged_df)
    merged_df_age = transform_age(merged_df)
    merged_df_os = transform_os(merged_df)

    load_task = load_to_ch(merged_df_gender, merged_df_age, merged_df_os)

    [df_feed_actions, df_message_actions] >> merged_df >> [
        merged_df_gender, merged_df_age, merged_df_os] >> load_task


dag = dag_sim_example()
