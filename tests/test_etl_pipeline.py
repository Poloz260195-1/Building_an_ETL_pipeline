import unittest
import pandas as pd
from unittest.mock import patch, MagicMock
import sys
import os

# Добавляем путь к модулю для импорта
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from Building_an_ETL_pipeline import dag_sim_example


class TestETLPipeline(unittest.TestCase):
    """Тесты для ETL-пайплайна"""

    def setUp(self):
        """Настройка тестов"""
        self.sample_feed_data = pd.DataFrame({
            'user_id': [1, 2, 3],
            'views': [10, 20, 30],
            'likes': [5, 10, 15]
        })
        
        self.sample_message_data = pd.DataFrame({
            'user_id': [1, 2, 3],
            'messages_sent': [2, 4, 6],
            'users_sent': [1, 2, 3],
            'messages_received': [1, 3, 5],
            'users_received': [1, 2, 2]
        })

    def test_get_actions_structure(self):
        """Тест структуры данных get_actions"""
        with patch('pandahouse.read_clickhouse') as mock_read:
            mock_read.return_value = self.sample_feed_data
            
            # Получаем функцию из DAG
            dag = dag_sim_example()
            get_actions_task = dag.task_dict['get_actions']
            
            result = get_actions_task.function()
            
            # Проверяем структуру данных
            self.assertIn('user_id', result.columns)
            self.assertIn('views', result.columns)
            self.assertIn('likes', result.columns)
            self.assertEqual(len(result), 3)

    def test_get_messages_structure(self):
        """Тест структуры данных get_messages"""
        with patch('pandahouse.read_clickhouse') as mock_read:
            mock_read.return_value = self.sample_message_data
            
            # Получаем функцию из DAG
            dag = dag_sim_example()
            get_messages_task = dag.task_dict['get_messages']
            
            result = get_messages_task.function()
            
            # Проверяем структуру данных
            self.assertIn('user_id', result.columns)
            self.assertIn('messages_sent', result.columns)
            self.assertIn('users_sent', result.columns)
            self.assertIn('messages_received', result.columns)
            self.assertIn('users_received', result.columns)

    def test_merge_data_functionality(self):
        """Тест объединения данных"""
        with patch('pandahouse.read_clickhouse') as mock_read:
            mock_read.return_value = pd.DataFrame({
                'user_id': [1, 2, 3],
                'event_date': ['2025-01-01'] * 3,
                'gender': ['M', 'F', 'M'],
                'age': [25, 30, 35],
                'os': ['iOS', 'Android', 'iOS']
            })
            
            # Получаем функцию из DAG
            dag = dag_sim_example()
            merge_task = dag.task_dict['merge_data']
            
            result = merge_task.function(self.sample_feed_data, self.sample_message_data)
            
            # Проверяем объединение
            self.assertIn('user_id', result.columns)
            self.assertIn('views', result.columns)
            self.assertIn('likes', result.columns)
            self.assertIn('messages_sent', result.columns)
            self.assertIn('gender', result.columns)
            self.assertIn('age', result.columns)
            self.assertIn('os', result.columns)

    def test_transform_gender_functionality(self):
        """Тест трансформации по полу"""
        sample_merged_data = pd.DataFrame({
            'event_date': ['2025-01-01'] * 6,
            'gender': ['M', 'M', 'M', 'F', 'F', 'F'],
            'views': [10, 20, 30, 15, 25, 35],
            'likes': [5, 10, 15, 8, 12, 18],
            'messages_sent': [2, 4, 6, 3, 5, 7],
            'users_sent': [1, 2, 3, 2, 3, 4],
            'messages_received': [1, 3, 5, 2, 4, 6],
            'users_received': [1, 2, 2, 1, 2, 3]
        })
        
        # Получаем функцию из DAG
        dag = dag_sim_example()
        transform_gender_task = dag.task_dict['transform_gender']
        
        result = transform_gender_task.function(sample_merged_data)
        
        # Проверяем агрегацию
        self.assertIn('dimension', result.columns)
        self.assertIn('dimension_value', result.columns)
        self.assertEqual(result['dimension'].iloc[0], 'gender')
        self.assertEqual(len(result), 2)  # M и F

    def test_transform_age_functionality(self):
        """Тест трансформации по возрасту"""
        sample_merged_data = pd.DataFrame({
            'event_date': ['2025-01-01'] * 6,
            'age': [25, 25, 30, 30, 35, 35],
            'views': [10, 20, 30, 15, 25, 35],
            'likes': [5, 10, 15, 8, 12, 18],
            'messages_sent': [2, 4, 6, 3, 5, 7],
            'users_sent': [1, 2, 3, 2, 3, 4],
            'messages_received': [1, 3, 5, 2, 4, 6],
            'users_received': [1, 2, 2, 1, 2, 3]
        })
        
        # Получаем функцию из DAG
        dag = dag_sim_example()
        transform_age_task = dag.task_dict['transform_age']
        
        result = transform_age_task.function(sample_merged_data)
        
        # Проверяем агрегацию
        self.assertIn('dimension', result.columns)
        self.assertIn('dimension_value', result.columns)
        self.assertEqual(result['dimension'].iloc[0], 'age')
        self.assertEqual(len(result), 3)  # 25, 30, 35

    def test_transform_os_functionality(self):
        """Тест трансформации по операционной системе"""
        sample_merged_data = pd.DataFrame({
            'event_date': ['2025-01-01'] * 6,
            'os': ['iOS', 'iOS', 'Android', 'Android', 'iOS', 'Android'],
            'views': [10, 20, 30, 15, 25, 35],
            'likes': [5, 10, 15, 8, 12, 18],
            'messages_sent': [2, 4, 6, 3, 5, 7],
            'users_sent': [1, 2, 3, 2, 3, 4],
            'messages_received': [1, 3, 5, 2, 4, 6],
            'users_received': [1, 2, 2, 1, 2, 3]
        })
        
        # Получаем функцию из DAG
        dag = dag_sim_example()
        transform_os_task = dag.task_dict['transform_os']
        
        result = transform_os_task.function(sample_merged_data)
        
        # Проверяем агрегацию
        self.assertIn('dimension', result.columns)
        self.assertIn('dimension_value', result.columns)
        self.assertEqual(result['dimension'].iloc[0], 'os')
        self.assertEqual(len(result), 2)  # iOS и Android

    def test_load_to_ch_functionality(self):
        """Тест загрузки в ClickHouse"""
        sample_gender_data = pd.DataFrame({
            'event_date': ['2025-01-01'],
            'dimension': ['gender'],
            'dimension_value': ['M'],
            'views': [60],
            'likes': [30],
            'messages_sent': [12],
            'users_sent': [6],
            'messages_received': [9],
            'users_received': [5]
        })
        
        sample_age_data = pd.DataFrame({
            'event_date': ['2025-01-01'],
            'dimension': ['age'],
            'dimension_value': ['25'],
            'views': [30],
            'likes': [15],
            'messages_sent': [6],
            'users_sent': [3],
            'messages_received': [4],
            'users_received': [3]
        })
        
        sample_os_data = pd.DataFrame({
            'event_date': ['2025-01-01'],
            'dimension': ['os'],
            'dimension_value': ['iOS'],
            'views': [55],
            'likes': [27],
            'messages_sent': [11],
            'users_sent': [5],
            'messages_received': [8],
            'users_received': [4]
        })
        
        with patch('pandahouse.to_clickhouse') as mock_to_ch:
            mock_to_ch.return_value = None
            
            # Получаем функцию из DAG
            dag = dag_sim_example()
            load_task = dag.task_dict['load_to_ch']
            
            result = load_task.function(sample_gender_data, sample_age_data, sample_os_data)
            
            # Проверяем, что функция была вызвана
            mock_to_ch.assert_called_once()
            self.assertIn("Данные загружены в таблицу", result)


if __name__ == '__main__':
    unittest.main() 