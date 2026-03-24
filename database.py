import sqlite3
import os

class Database:
    def __init__(self, db_path='cat_defecation.db'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.init_db()
    
    def connect(self):
        """连接到数据库"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
    
    def init_db(self):
        """初始化数据库表结构"""
        self.connect()
        
        # 创建排便记录表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS defecation_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            interval_hours REAL,
            hardness TEXT,
            amount TEXT,
            single_score REAL,
            daily_total REAL,
            two_day_total REAL,
            risk_index REAL,
            mucus INTEGER,
            vomiting TEXT,
            dose_3350 REAL,
            fish_oil REAL,
            cisapride REAL,
            notes TEXT
        )
        ''')
        
        self.conn.commit()
        self.close()
    
    def execute(self, query, params=()):
        """执行SQL查询"""
        self.connect()
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return True
        except Exception as e:
            print(f"数据库执行错误: {e}")
            return False
        finally:
            self.close()
    
    def fetch_all(self, query, params=()):
        """获取所有查询结果"""
        self.connect()
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"数据库查询错误: {e}")
            return []
        finally:
            self.close()
    
    def fetch_one(self, query, params=()):
        """获取单个查询结果"""
        self.connect()
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchone()
        except Exception as e:
            print(f"数据库查询错误: {e}")
            return None
        finally:
            self.close()
    
    def get_last_record(self):
        """获取最后一条记录"""
        query = "SELECT date, time FROM defecation_records ORDER BY id DESC LIMIT 1"
        return self.fetch_one(query)
