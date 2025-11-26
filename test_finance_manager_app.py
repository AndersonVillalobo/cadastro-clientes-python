import unittest
import pandas as pd
from finance_manager_app import DatabaseManager, FinanceManager

class TestDatabaseManager(unittest.TestCase):
    def setUp(self):
        # Use an in-memory SQLite database for testing
        self.db_manager = DatabaseManager(":memory:")
        self.db_manager.criar_tabela("teste", "id INTEGER PRIMARY KEY, nome TEXT")

    def tearDown(self):
        self.db_manager.close()

    def test_criar_tabela(self):
        # Check if the table was created
        query = "SELECT name FROM sqlite_master WHERE type='table' AND name='teste'"
        self.db_manager.cursor.execute(query)
        self.assertIsNotNone(self.db_manager.cursor.fetchone())

    def test_inserir_dados(self):
        self.db_manager.inserir_dados("teste", {"id": 1, "nome": "Teste"})
        # Check if the data was inserted
        df = pd.read_sql_query("SELECT * FROM teste", self.db_manager.conn)
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["nome"], "Teste")

    def test_corrigir_data(self):
        self.assertEqual(self.db_manager.corrigir_data("2024-07-28"), "2024-07-28")
        self.assertIsNone(self.db_manager.corrigir_data("2024/07/28"))
        self.assertIsNone(self.db_manager.corrigir_data("28-07-2024"))

class TestFinanceManager(unittest.TestCase):
    def setUp(self):
        # Use an in-memory SQLite database for testing
        self.db_manager = DatabaseManager(":memory:")
        self.finance_manager = FinanceManager(self.db_manager)

    def tearDown(self):
        self.db_manager.close()

    def test_setup_database(self):
        self.finance_manager.setup_database()
        # Check if tables were created
        query_despesas = "SELECT name FROM sqlite_master WHERE type='table' AND name='despesas'"
        query_receitas = "SELECT name FROM sqlite_master WHERE type='table' AND name='receitas'"
        self.db_manager.cursor.execute(query_despesas)
        self.assertIsNotNone(self.db_manager.cursor.fetchone())
        self.db_manager.cursor.execute(query_receitas)
        self.assertIsNotNone(self.db_manager.cursor.fetchone())

    def test_run_example(self):
        self.finance_manager.setup_database()
        self.finance_manager.run_example()
        # Check if data was inserted and corrected
        df_despesas = pd.read_sql_query("SELECT * FROM despesas", self.db_manager.conn)
        df_receitas = pd.read_sql_query("SELECT * FROM receitas", self.db_manager.conn)
        self.assertEqual(len(df_despesas), 1)
        self.assertEqual(len(df_receitas), 1)
        self.assertIsNone(df_receitas.iloc[0]["data"])

if __name__ == '__main__':
    unittest.main()
