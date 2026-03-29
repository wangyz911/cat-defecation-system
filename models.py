import sqlite3
from datetime import datetime, timedelta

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
        query = "SELECT date, time FROM defecation_records WHERE time != '' AND hardness != '' ORDER BY id DESC LIMIT 1"
        return self.fetch_one(query)

class DefecationRecord:
    def __init__(self):
        self.db = Database()
    
    def create(self, record):
        """创建新记录"""
        query = '''
        INSERT INTO defecation_records (
            date, time, interval_hours, hardness, amount, 
            single_score, daily_total, two_day_total, risk_index, 
            mucus, vomiting, dose_3350, fish_oil, cisapride, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (
            record['date'], record['time'], record['interval_hours'],
            record['hardness'], record['amount'], record['single_score'],
            record['daily_total'], record['two_day_total'], record['risk_index'],
            record['mucus'], record['vomiting'], record['dose_3350'],
            record['fish_oil'], record['cisapride'], record['notes']
        )
        return self.db.execute(query, params)
    
    def get_all(self):
        """获取所有记录"""
        query = "SELECT * FROM defecation_records ORDER BY date DESC, time DESC"
        return self.db.fetch_all(query)
    
    def get_by_date_range(self, start_date, end_date):
        """根据日期范围获取记录"""
        query = "SELECT * FROM defecation_records WHERE date BETWEEN ? AND ? ORDER BY date DESC, time DESC"
        return self.db.fetch_all(query, (start_date, end_date))
    
    def update(self, record_id, record):
        """更新记录"""
        query = '''
        UPDATE defecation_records SET 
            date = ?, time = ?, interval_hours = ?, hardness = ?, amount = ?, 
            single_score = ?, daily_total = ?, two_day_total = ?, risk_index = ?, 
            mucus = ?, vomiting = ?, dose_3350 = ?, fish_oil = ?, cisapride = ?, notes = ?
        WHERE id = ?
        '''
        params = (
            record['date'], record['time'], record['interval_hours'],
            record['hardness'], record['amount'], record['single_score'],
            record['daily_total'], record['two_day_total'], record['risk_index'],
            record['mucus'], record['vomiting'], record['dose_3350'],
            record['fish_oil'], record['cisapride'], record['notes'],
            record_id
        )
        return self.db.execute(query, params)
    
    def delete(self, record_id):
        """删除记录"""
        query = "DELETE FROM defecation_records WHERE id = ?"
        return self.db.execute(query, (record_id,))
    
    def get_last_record(self):
        """获取最后一条记录"""
        return self.db.get_last_record()
    
    def get_last_full_record(self):
        """获取最后一条完整记录"""
        query = "SELECT * FROM defecation_records ORDER BY id DESC LIMIT 1"
        return self.db.fetch_one(query)
    
    def calculate_interval(self, last_date, last_time):
        """计算时间间隔"""
        if not last_date or not last_time:
            return 0
        
        try:
            last_datetime = datetime.strptime(f"{last_date} {last_time}", "%Y-%m-%d %H:%M:%S")
            current_datetime = datetime.now()
            interval = (current_datetime - last_datetime).total_seconds() / 3600
            return round(interval, 2)
        except Exception as e:
            print(f"计算时间间隔错误: {e}")
            return 0

    def recalculate_totals(self):
        """
        Recalculate daily_total and two_day_total for all rows.
        daily_total: sum(single_score) for same date.
        two_day_total: daily_total(current_date) + daily_total(previous_date).
        """
        records = self.get_all()
        if not records:
            return True

        daily_sum = {}
        for row in records:
            date_str = row[1]
            score_raw = row[6]
            if not date_str:
                continue
            try:
                score = float(score_raw) if score_raw is not None else 0.0
            except Exception:
                score = 0.0
            daily_sum[date_str] = daily_sum.get(date_str, 0.0) + score

        two_day_sum = {}
        for date_str, day_total in daily_sum.items():
            try:
                prev_date = (datetime.strptime(date_str, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            except Exception:
                prev_date = None
            two_day_sum[date_str] = day_total + (daily_sum.get(prev_date, 0.0) if prev_date else 0.0)

        success = True
        for row in records:
            record_id = row[0]
            date_str = row[1]
            if not date_str:
                continue
            day_total = round(daily_sum.get(date_str, 0.0), 2)
            two_day_total = round(two_day_sum.get(date_str, day_total), 2)
            if not self.db.execute(
                "UPDATE defecation_records SET daily_total = ?, two_day_total = ? WHERE id = ?",
                (day_total, two_day_total, record_id),
            ):
                success = False

        return success
