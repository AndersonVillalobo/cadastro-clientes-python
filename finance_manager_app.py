import sqlite3
import pandas as pd
import re

class DatabaseManager:
    def __init__(self, db_name):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()

    def criar_tabela(self, nome_tabela, colunas):
        query = f"CREATE TABLE IF NOT EXISTS {nome_tabela} ({colunas})"
        self.cursor.execute(query)
        self.conn.commit()

    def inserir_dados(self, tabela, dados):
        dicas = {
            "despesas": {
                "data": "Formato: AAAA-MM-DD",
                "valor": "Use ponto para separar decimais. Ex: 1234.56",
                "moeda": "Use código de 3 letras. Ex: BRL, USD, EUR"
            },
            "receitas": {
                "data": "Formato: AAAA-MM-DD",
                "valor": "Use ponto para separar decimais. Ex: 1234.56",
                "moeda": "Use código de 3 letras. Ex: BRL, USD, EUR"
            }
        }
        try:
            colunas = ', '.join(dados.keys())
            placeholders = ', '.join(['?'] * len(dados))
            query = f"INSERT INTO {tabela} ({colunas}) VALUES ({placeholders})"
            self.cursor.execute(query, tuple(dados.values()))
            self.conn.commit()
            print(f"Dados inseridos com sucesso na tabela {tabela}.")
            print("Dicas:")
            for coluna, valor in dados.items():
                if coluna in dicas.get(tabela, {}):
                    print(f"- {coluna}: {dicas[tabela][coluna]}")
        except Exception as e:
            print(f"Erro ao inserir dados: {e}")

    def corrigir_erros(self, tabela):
        try:
            df = pd.read_sql_query(f"SELECT * FROM {tabela}", self.conn)
            df['data'] = df['data'].apply(self.corrigir_data)
            df.to_sql(tabela, self.conn, if_exists='replace', index=False)
            print(f"Erros corrigidos na tabela {tabela}.")
        except Exception as e:
            print(f"Erro ao corrigir erros: {e}")

    @staticmethod
    def corrigir_data(data):
        if re.match(r'\d{4}-\d{2}-\d{2}', data):
            return data
        else:
            return None

    def close(self):
        self.conn.close()

class FinanceManager:
    def __init__(self, db_manager):
        self.db_manager = db_manager

    def setup_database(self):
        self.db_manager.criar_tabela("despesas", "id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, descricao TEXT, valor REAL, categoria TEXT, moeda TEXT")
        self.db_manager.criar_tabela("receitas", "id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, descricao TEXT, valor REAL, categoria TEXT, moeda TEXT")

    def run_example(self):
        self.db_manager.inserir_dados("despesas", {"data": "2024-07-26", "descricao": "Aluguel", "valor": 1500.00, "categoria": "Moradia", "moeda": "BRL"})
        self.db_manager.inserir_dados("receitas", {"data": "2024/07/27", "descricao": "Salário", "valor": 5000, "categoria": "Salário", "moeda": "BRL"})
        self.db_manager.corrigir_erros("receitas")

def main():
    db_manager = DatabaseManager("financas_globais.db")
    finance_manager = FinanceManager(db_manager)
    finance_manager.setup_database()
    finance_manager.run_example()
    db_manager.close()

if __name__ == "__main__":
    main()
