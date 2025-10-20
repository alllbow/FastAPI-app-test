"""
Простой GUI для просмотра базы данных SQLite
"""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
from datetime import datetime


class DatabaseViewer:
    """GUI для просмотра базы данных"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Task Management Database Viewer")
        self.root.geometry("1000x700")
        
        self.db_path = "tasks.db"
        self.conn = None
        
        self.setup_ui()
        self.connect_database()
    
    def setup_ui(self):
        """Настройка интерфейса"""
        # Главный фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="🗄️ Task Management Database Viewer", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(button_frame, text="📊 Показать все задачи", 
                 command=self.show_all_tasks).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="📈 Статистика", 
                 command=self.show_statistics).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="🔍 Выполненные", 
                 command=self.show_completed).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="⏳ Невыполненные", 
                 command=self.show_pending).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="🔄 Обновить", 
                 command=self.refresh_data).pack(side=tk.LEFT, padx=(0, 5))
        
        # Поле для SQL запросов
        sql_frame = ttk.LabelFrame(main_frame, text="💻 SQL Запрос", padding="5")
        sql_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.sql_entry = ttk.Entry(sql_frame, width=80)
        self.sql_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.sql_entry.insert(0, "SELECT * FROM tasks ORDER BY created_at DESC")
        
        ttk.Button(sql_frame, text="▶️ Выполнить", 
                 command=self.execute_sql).pack(side=tk.RIGHT)
        
        # Область вывода результатов
        result_frame = ttk.LabelFrame(main_frame, text="📋 Результаты", padding="5")
        result_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.result_text = scrolledtext.ScrolledText(result_frame, height=20, width=100)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
    
    def connect_database(self):
        """Подключение к базе данных"""
        try:
            if not os.path.exists(self.db_path):
                self.log_message(f"❌ База данных {self.db_path} не найдена")
                return False
            
            self.conn = sqlite3.connect(self.db_path)
            self.log_message(f"✅ Подключение к базе данных {self.db_path} успешно")
            return True
        except Exception as e:
            self.log_message(f"❌ Ошибка подключения к БД: {e}")
            return False
    
    def log_message(self, message):
        """Добавляет сообщение в область результатов"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.result_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.result_text.see(tk.END)
        self.root.update()
    
    def execute_query(self, query, description=""):
        """Выполняет SQL запрос и выводит результаты"""
        if not self.conn:
            self.log_message("❌ Нет подключения к базе данных")
            return
        
        try:
            cursor = self.conn.cursor()
            cursor.execute(query)
            results = cursor.fetchall()
            
            if description:
                self.log_message(f"🔍 {description}")
            
            if results:
                # Получаем названия колонок
                columns = [desc[0] for desc in cursor.description]
                
                # Выводим заголовки
                header = " | ".join([f"{col:<15}" for col in columns])
                self.log_message(header)
                self.log_message("-" * len(header))
                
                # Выводим данные
                for row in results:
                    row_str = " | ".join([f"{str(val):<15}" for val in row])
                    self.log_message(row_str)
                
                self.log_message(f"📊 Найдено {len(results)} записей")
            else:
                self.log_message("📭 Запрос не вернул результатов")
            
            self.log_message("")  # Пустая строка для разделения
            
        except Exception as e:
            self.log_message(f"❌ Ошибка выполнения запроса: {e}")
    
    def show_all_tasks(self):
        """Показывает все задачи"""
        query = """
        SELECT id, name, priority, category, is_completed, created_at 
        FROM tasks 
        ORDER BY created_at DESC
        """
        self.execute_query(query, "Все задачи")
    
    def show_statistics(self):
        """Показывает статистику"""
        queries = [
            ("Общая статистика", "SELECT COUNT(*) as total, SUM(CASE WHEN is_completed = 1 THEN 1 ELSE 0 END) as completed FROM tasks"),
            ("По приоритетам", "SELECT priority, COUNT(*) as count FROM tasks GROUP BY priority ORDER BY priority DESC"),
            ("По категориям", "SELECT category, COUNT(*) as count FROM tasks WHERE category IS NOT NULL GROUP BY category ORDER BY count DESC"),
            ("По датам", "SELECT DATE(created_at) as date, COUNT(*) as count FROM tasks GROUP BY DATE(created_at) ORDER BY date DESC")
        ]
        
        for description, query in queries:
            self.execute_query(query, description)
    
    def show_completed(self):
        """Показывает выполненные задачи"""
        query = """
        SELECT id, name, priority, category, created_at 
        FROM tasks 
        WHERE is_completed = 1 
        ORDER BY priority DESC, created_at DESC
        """
        self.execute_query(query, "Выполненные задачи")
    
    def show_pending(self):
        """Показывает невыполненные задачи"""
        query = """
        SELECT id, name, priority, category, created_at 
        FROM tasks 
        WHERE is_completed = 0 
        ORDER BY priority DESC, created_at DESC
        """
        self.execute_query(query, "Невыполненные задачи")
    
    def execute_sql(self):
        """Выполняет пользовательский SQL запрос"""
        query = self.sql_entry.get().strip()
        if not query:
            messagebox.showwarning("Предупреждение", "Введите SQL запрос")
            return
        
        self.execute_query(query, f"Пользовательский запрос: {query}")
    
    def refresh_data(self):
        """Обновляет данные"""
        self.result_text.delete(1.0, tk.END)
        self.log_message("🔄 Данные обновлены")
        self.show_all_tasks()
    
    def run(self):
        """Запускает приложение"""
        self.root.mainloop()


def main():
    """Основная функция"""
    root = tk.Tk()
    app = DatabaseViewer(root)
    app.run()


if __name__ == "__main__":
    main()
