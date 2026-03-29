import sys
import tkinter as tk
from tkinter import ttk
from datetime import datetime, date, timedelta
from models import DefecationRecord
from tkinter import filedialog, messagebox

# 灏濊瘯瀵煎叆pandas锛屽鏋滃け璐ュ垯鏍囪涓轰笉鍙敤
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("pandas库未安装，导入功能不可用")

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    plt.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "SimHei",
        "SimSun",
        "Arial Unicode MS",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("猫排便记录管理系统")
        self.geometry("1200x800")
        
        try:
            self.record_model = DefecationRecord()
            print("模型初始化成功")
        except Exception as e:
            print(f"模型初始化错误: {e}")
            self.record_model = None
        
        self.init_ui()
        if self.record_model:
            self.load_records()
    
    def init_ui(self):
        """Initialize UI."""
        # 鍒涘缓鑿滃崟鏍?
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        # 鏂囦欢鑿滃崟
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="导入数据", command=self.import_data)
        file_menu.add_command(label="导出数据", command=self.export_data)
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 鎿嶄綔鑿滃崟
        action_menu = tk.Menu(menubar, tearoff=0)
        action_menu.add_command(label="添加记录", command=self.add_record)
        menubar.add_cascade(label="操作", menu=action_menu)
        
        # 鍒嗘瀽鑿滃崟
        analysis_menu = tk.Menu(menubar, tearoff=0)
        analysis_menu.add_command(label="排便趋势分析", command=self.show_analysis)
        menubar.add_cascade(label="分析", menu=analysis_menu)
        
        # 绛涢€夊尯鍩?
        filter_frame = tk.Frame(self)
        filter_frame.pack(pady=10, fill=tk.X)
        
        # 鏃ユ湡绛涢€?
        tk.Label(filter_frame, text="开始日期:").pack(side=tk.LEFT, padx=5)
        self.start_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        start_date_entry = tk.Entry(filter_frame, textvariable=self.start_date_var, width=12)
        start_date_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(filter_frame, text="结束日期:").pack(side=tk.LEFT, padx=5)
        self.end_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        end_date_entry = tk.Entry(filter_frame, textvariable=self.end_date_var, width=12)
        end_date_entry.pack(side=tk.LEFT, padx=5)
        
        # 纭害绛涢€?
        tk.Label(filter_frame, text="硬度:").pack(side=tk.LEFT, padx=5)
        self.hardness_var = tk.StringVar(value="全部")
        hardness_combo = ttk.Combobox(filter_frame, textvariable=self.hardness_var, values=["全部", "偏硬", "正常", "偏软"], width=8)
        hardness_combo.pack(side=tk.LEFT, padx=5)

        # 鎺掑簭鏂瑰紡
        tk.Label(filter_frame, text="排序:").pack(side=tk.LEFT, padx=5)
        self.sort_var = tk.StringVar(value="日期降序")
        sort_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.sort_var,
            values=["日期降序", "日期升序"],
            width=10,
            state="readonly",
        )
        sort_combo.pack(side=tk.LEFT, padx=5)
        sort_combo.bind("<<ComboboxSelected>>", lambda e: self.search_records())
        
        # 鎼滅储鎸夐挳
        search_button = tk.Button(filter_frame, text="搜索", command=self.search_records)
        search_button.pack(side=tk.LEFT, padx=5)
        
        # 鏁版嵁琛ㄦ牸
        table_frame = tk.Frame(self)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 鍒涘缓Treeview
        columns = [
            "ID", "日期", "时间", "间隔(小时)", "硬度", "量",
            "单次评分", "当日总量", "近2日总量", "风险指数",
            "黏液", "呕吐", "3350剂量", "鱼油", "西沙必利", "备注",
        ]
        
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        # 璁剧疆鍒楀
        column_widths = [50, 100, 100, 100, 80, 150, 80, 80, 80, 80, 60, 60, 80, 60, 80, 200]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)
        
        # 娣诲姞婊氬姩鏉?
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # 鎸夐挳鍖哄煙
        button_frame = tk.Frame(self)
        button_frame.pack(pady=10, fill=tk.X)
        
        add_button = tk.Button(button_frame, text="添加记录", command=self.add_record)
        add_button.pack(side=tk.LEFT, padx=10)
        
        edit_button = tk.Button(button_frame, text="编辑记录", command=self.edit_record)
        edit_button.pack(side=tk.LEFT, padx=10)
        
        delete_button = tk.Button(button_frame, text="删除记录", command=self.delete_record)
        delete_button.pack(side=tk.LEFT, padx=10)
        
        refresh_button = tk.Button(button_frame, text="刷新", command=self.load_records)
        refresh_button.pack(side=tk.LEFT, padx=10)

    def _safe_datetime_key(self, record):
        date_str = str(record[1] or "").strip()
        time_str = str(record[2] or "").strip()

        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
        except Exception:
            date_obj = date.min

        if time_str:
            if time_str.count(":") == 1:
                time_str += ":00"
            try:
                time_obj = datetime.strptime(time_str, "%H:%M:%S").time()
            except Exception:
                time_obj = datetime.min.time()
        else:
            time_obj = datetime.min.time()

        return date_obj, time_obj

    def _sort_records(self, records):
        ascending = getattr(self, "sort_var", tk.StringVar(value="日期降序")).get() == "日期升序"
        return sorted(records, key=self._safe_datetime_key, reverse=not ascending)

    def _render_records(self, records):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in records:
            mucus = "是" if record[10] else "否"
            values = list(record)
            values[10] = mucus
            self.tree.insert("", tk.END, values=values)

    def _calculate_interval_by_datetime(self, current_date, current_time, exclude_id=None):
        """根据目标日期时间，向前查找最近一次有效排便并计算间隔小时。"""
        try:
            if not current_date or not current_time:
                return 0

            current_time_str = str(current_time).strip()
            if current_time_str.count(":") == 1:
                current_time_str += ":00"
            current_dt = datetime.strptime(f"{current_date} {current_time_str}", "%Y-%m-%d %H:%M:%S")

            exclude = int(exclude_id) if exclude_id is not None else None
            previous_dt = None

            for row in self.record_model.get_all():
                rid = row[0]
                date_str = str(row[1] or "").strip()
                time_str = str(row[2] or "").strip()
                hardness_str = str(row[4] or "").strip()

                if exclude is not None and rid == exclude:
                    continue
                if not date_str or not time_str or not hardness_str:
                    continue

                if time_str.count(":") == 1:
                    time_str += ":00"

                try:
                    candidate_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M:%S")
                except Exception:
                    continue

                if candidate_dt < current_dt and (previous_dt is None or candidate_dt > previous_dt):
                    previous_dt = candidate_dt

            if previous_dt is None:
                return 0

            return round((current_dt - previous_dt).total_seconds() / 3600, 2)
        except Exception:
            return 0
    
    def load_records(self):
        """Load records into table."""
        if not self.record_model:
            return
        
        try:
            records = self.record_model.get_all()
            records = self._sort_records(records)
            print(f"加载到 {len(records)} 条记录")
            self._render_records(records)
        except Exception as e:
            print(f"加载记录错误: {e}")
    
    def search_records(self):
        """搜索记录"""
        if not self.record_model:
            return
        
        start_date = self.start_date_var.get()
        end_date = self.end_date_var.get()
        hardness = self.hardness_var.get()
        
        try:
            records = self.record_model.get_by_date_range(start_date, end_date)

            # 杩囨护纭害
            if hardness != "全部":
                records = [r for r in records if r[4] == hardness]
            records = self._sort_records(records)
            self._render_records(records)
        except Exception as e:
            print(f"搜索记录错误: {e}")
    
    def add_record(self):
        """添加记录"""
        # 创建添加记录对话框
        dialog = tk.Toplevel(self)
        dialog.title("添加记录")
        dialog.geometry("600x500")
        
        # 鍒涘缓琛ㄥ崟
        form_frame = tk.Frame(dialog)
        form_frame.pack(pady=20, padx=20)
        
        # 日期
        tk.Label(form_frame, text="日期:").grid(row=0, column=0, sticky=tk.W, pady=5)
        date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        date_entry = tk.Entry(form_frame, textvariable=date_var, width=20)
        date_entry.grid(row=0, column=1, pady=5)
        
        # 时间
        tk.Label(form_frame, text="时间:").grid(row=0, column=2, sticky=tk.W, pady=5)
        time_var = tk.StringVar(value=datetime.now().strftime("%H:%M:%S"))
        time_entry = tk.Entry(form_frame, textvariable=time_var, width=20)
        time_entry.grid(row=0, column=3, pady=5)
        
        # 自动计算间隔小时
        tk.Label(form_frame, text="间隔(小时):").grid(row=1, column=0, sticky=tk.W, pady=5)
        interval_var = tk.DoubleVar(value=0)
        interval_entry = tk.Entry(form_frame, textvariable=interval_var, width=20, state='readonly')
        interval_entry.grid(row=1, column=1, pady=5)
        
        # 获取上一条记录
        last_full_record = self.record_model.get_last_full_record()
        interval_var.set(self._calculate_interval_by_datetime(date_var.get(), time_var.get()))
        
        # 硬度
        tk.Label(form_frame, text="硬度:").grid(row=1, column=2, sticky=tk.W, pady=5)
        hardness_var = tk.StringVar(value="正常")
        if last_full_record:
            hardness_var.set(last_full_record[4])
        hardness_combo = ttk.Combobox(form_frame, textvariable=hardness_var, values=["偏硬", "正常", "偏软"], width=18)
        hardness_combo.grid(row=1, column=3, pady=5)
        
        # 量
        tk.Label(form_frame, text="量:").grid(row=2, column=0, sticky=tk.W, pady=5)
        amount_var = tk.StringVar()
        if last_full_record:
            amount_var.set(last_full_record[5])
        amount_entry = tk.Entry(form_frame, textvariable=amount_var, width=40)
        amount_entry.grid(row=2, column=1, columnspan=3, pady=5)
        
        # 单次评分
        tk.Label(form_frame, text="单次评分:").grid(row=3, column=0, sticky=tk.W, pady=5)
        single_score_var = tk.DoubleVar(value=1.0)
        if last_full_record:
            single_score_var.set(last_full_record[6])
        single_score_entry = tk.Entry(form_frame, textvariable=single_score_var, width=20)
        single_score_entry.grid(row=3, column=1, pady=5)
        
        # 当日总量
        tk.Label(form_frame, text="当日总量:").grid(row=3, column=2, sticky=tk.W, pady=5)
        daily_total_var = tk.DoubleVar(value=1.0)
        if last_full_record:
            daily_total_var.set(last_full_record[7])
        daily_total_entry = tk.Entry(form_frame, textvariable=daily_total_var, width=20, state='readonly')
        daily_total_entry.grid(row=3, column=3, pady=5)
        
        # 近2日总量
        tk.Label(form_frame, text="近2日总量:").grid(row=4, column=0, sticky=tk.W, pady=5)
        two_day_total_var = tk.DoubleVar(value=1.0)
        if last_full_record:
            two_day_total_var.set(last_full_record[8])
        two_day_total_entry = tk.Entry(form_frame, textvariable=two_day_total_var, width=20, state='readonly')
        two_day_total_entry.grid(row=4, column=1, pady=5)
        
        # 风险指数
        tk.Label(form_frame, text="风险指数:").grid(row=4, column=2, sticky=tk.W, pady=5)
        risk_index_var = tk.DoubleVar(value=0.0)
        if last_full_record:
            risk_index_var.set(last_full_record[9])
        risk_index_entry = tk.Entry(form_frame, textvariable=risk_index_var, width=20)
        risk_index_entry.grid(row=4, column=3, pady=5)
        
        # 黏液
        tk.Label(form_frame, text="黏液:").grid(row=5, column=0, sticky=tk.W, pady=5)
        mucus_var = tk.IntVar(value=0)
        if last_full_record:
            mucus_var.set(last_full_record[10])
        mucus_check = tk.Checkbutton(form_frame, variable=mucus_var)
        mucus_check.grid(row=5, column=1, pady=5)

        # 呕吐
        tk.Label(form_frame, text="呕吐:").grid(row=5, column=2, sticky=tk.W, pady=5)
        vomiting_var = tk.StringVar()
        if last_full_record:
            vomiting_var.set(last_full_record[11])
        vomiting_entry = tk.Entry(form_frame, textvariable=vomiting_var, width=20)
        vomiting_entry.grid(row=5, column=3, pady=5)

        # 3350剂量
        tk.Label(form_frame, text="3350剂量(g):").grid(row=6, column=0, sticky=tk.W, pady=5)
        dose_3350_var = tk.DoubleVar(value=0.0)
        if last_full_record:
            dose_3350_var.set(last_full_record[12])
        dose_3350_entry = tk.Entry(form_frame, textvariable=dose_3350_var, width=20)
        dose_3350_entry.grid(row=6, column=1, pady=5)
        
        # 鱼油
        tk.Label(form_frame, text="鱼油(ml):").grid(row=6, column=2, sticky=tk.W, pady=5)
        fish_oil_var = tk.DoubleVar(value=0.0)
        if last_full_record:
            fish_oil_var.set(last_full_record[13])
        fish_oil_entry = tk.Entry(form_frame, textvariable=fish_oil_var, width=20)
        fish_oil_entry.grid(row=6, column=3, pady=5)
        
        # 西沙必利
        tk.Label(form_frame, text="西沙必利(mg):").grid(row=7, column=0, sticky=tk.W, pady=5)
        cisapride_var = tk.DoubleVar(value=0.0)
        if last_full_record:
            cisapride_var.set(last_full_record[14])
        cisapride_entry = tk.Entry(form_frame, textvariable=cisapride_var, width=20)
        cisapride_entry.grid(row=7, column=1, pady=5)
        
        # 备注
        tk.Label(form_frame, text="备注:").grid(row=8, column=0, sticky=tk.NW, pady=5)
        notes_var = tk.StringVar()
        notes_text = tk.Text(form_frame, height=5, width=40)
        if last_full_record and last_full_record[15]:
            notes_text.insert(1.0, last_full_record[15])
        notes_text.grid(row=8, column=1, columnspan=3, pady=5)

        # 未排便选项
        has_defecation_var = tk.IntVar(value=1)
        has_defecation_check = tk.Checkbutton(form_frame, text="已排便", variable=has_defecation_var)
        has_defecation_check.grid(row=9, column=0, sticky=tk.W, pady=5)

        def toggle_defecation_fields():
            enabled = has_defecation_var.get() == 1
            state = "normal" if enabled else "disabled"

            time_entry.config(state=state)
            hardness_combo.config(state=state)
            amount_entry.config(state=state)
            single_score_entry.config(state=state)
            risk_index_entry.config(state=state)
            mucus_check.config(state=state)
            vomiting_entry.config(state=state)

            if not enabled:
                time_var.set("")
                interval_var.set(0)
                hardness_var.set("")
                amount_var.set("")
                single_score_var.set(0)
                risk_index_var.set(0)
                mucus_var.set(0)
                vomiting_var.set("")
            else:
                if not time_var.get():
                    time_var.set(datetime.now().strftime("%H:%M:%S"))
                if not hardness_var.get():
                    hardness_var.set("正常")
                interval_var.set(self._calculate_interval_by_datetime(date_var.get(), time_var.get()))

        has_defecation_check.config(command=toggle_defecation_fields)

        def recalc_interval_live(*_):
            if has_defecation_var.get() == 1:
                interval_var.set(self._calculate_interval_by_datetime(date_var.get(), time_var.get()))
            else:
                interval_var.set(0)

        date_var.trace_add("write", recalc_interval_live)
        time_var.trace_add("write", recalc_interval_live)
        
        # 鎸夐挳鍖哄煙
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        
        def save_record():
            try:
                if has_defecation_var.get() == 1:
                    record = {
                        'date': date_var.get(),
                        'time': time_var.get(),
                        'interval_hours': interval_var.get(),
                        'hardness': hardness_var.get(),
                        'amount': amount_var.get(),
                        'single_score': single_score_var.get(),
                        'daily_total': 0,
                        'two_day_total': 0,
                        'risk_index': risk_index_var.get(),
                        'mucus': mucus_var.get(),
                        'vomiting': vomiting_var.get(),
                        'dose_3350': dose_3350_var.get(),
                        'fish_oil': fish_oil_var.get(),
                        'cisapride': cisapride_var.get(),
                        'notes': notes_text.get(1.0, tk.END).strip()
                    }
                else:
                    record = {
                        'date': date_var.get(),
                        'time': '',
                        'interval_hours': 0,
                        'hardness': '',
                        'amount': '',
                        'single_score': 0,
                        'daily_total': 0,
                        'two_day_total': 0,
                        'risk_index': 0,
                        'mucus': 0,
                        'vomiting': '',
                        'dose_3350': dose_3350_var.get(),
                        'fish_oil': fish_oil_var.get(),
                        'cisapride': cisapride_var.get(),
                        'notes': notes_text.get(1.0, tk.END).strip()
                    }
                
                if self.record_model.create(record):
                    self.record_model.recalculate_totals()
                    print("记录添加成功")
                    self.load_records()
                    dialog.destroy()
                else:
                    print("记录添加失败")
            except Exception as e:
                print(f"保存记录错误: {e}")
        
        save_button = tk.Button(button_frame, text="保存", command=save_record)
        save_button.pack(side=tk.LEFT, padx=10)
        
        cancel_button = tk.Button(button_frame, text="取消", command=dialog.destroy)
        cancel_button.pack(side=tk.LEFT, padx=10)
    
    def edit_record(self):
        """编辑记录"""
        selected_item = self.tree.selection()
        if not selected_item:
            print("请选择要编辑的记录")
            return
        
        item = self.tree.item(selected_item[0])
        values = item["values"]
        record_id = values[0]
        
        # 鍒涘缓缂栬緫璁板綍瀵硅瘽妗?
        dialog = tk.Toplevel(self)
        dialog.title("编辑记录")
        dialog.geometry("600x500")
        
        # 鍒涘缓琛ㄥ崟
        form_frame = tk.Frame(dialog)
        form_frame.pack(pady=20, padx=20)
        
        # 鏃ユ湡
        tk.Label(form_frame, text="日期:").grid(row=0, column=0, sticky=tk.W, pady=5)
        date_var = tk.StringVar(value=values[1])
        date_entry = tk.Entry(form_frame, textvariable=date_var, width=20)
        date_entry.grid(row=0, column=1, pady=5)
        
        # 鏃堕棿
        tk.Label(form_frame, text="时间:").grid(row=0, column=2, sticky=tk.W, pady=5)
        time_var = tk.StringVar(value=values[2])
        time_entry = tk.Entry(form_frame, textvariable=time_var, width=20)
        time_entry.grid(row=0, column=3, pady=5)
        
        # 闂撮殧灏忔椂
        tk.Label(form_frame, text="间隔(小时):").grid(row=1, column=0, sticky=tk.W, pady=5)
        interval_var = tk.DoubleVar(value=values[3])
        interval_entry = tk.Entry(form_frame, textvariable=interval_var, width=20, state='readonly')
        interval_entry.grid(row=1, column=1, pady=5)
        
        # 纭害
        tk.Label(form_frame, text="硬度:").grid(row=1, column=2, sticky=tk.W, pady=5)
        hardness_var = tk.StringVar(value=values[4])
        hardness_combo = ttk.Combobox(form_frame, textvariable=hardness_var, values=["偏硬", "正常", "偏软"], width=18)
        hardness_combo.grid(row=1, column=3, pady=5)
        
        # 閲?
        tk.Label(form_frame, text="量:").grid(row=2, column=0, sticky=tk.W, pady=5)
        amount_var = tk.StringVar(value=values[5])
        amount_entry = tk.Entry(form_frame, textvariable=amount_var, width=40)
        amount_entry.grid(row=2, column=1, columnspan=3, pady=5)
        
        # 鍗曟璇勫垎
        tk.Label(form_frame, text="单次评分:").grid(row=3, column=0, sticky=tk.W, pady=5)
        single_score_var = tk.DoubleVar(value=values[6])
        single_score_entry = tk.Entry(form_frame, textvariable=single_score_var, width=20)
        single_score_entry.grid(row=3, column=1, pady=5)
        
        # 褰撴棩鎬婚噺
        tk.Label(form_frame, text="当日总量:").grid(row=3, column=2, sticky=tk.W, pady=5)
        daily_total_var = tk.DoubleVar(value=values[7])
        daily_total_entry = tk.Entry(form_frame, textvariable=daily_total_var, width=20, state='readonly')
        daily_total_entry.grid(row=3, column=3, pady=5)
        
        # 杩?鏃ユ€婚噺
        tk.Label(form_frame, text="近2日总量:").grid(row=4, column=0, sticky=tk.W, pady=5)
        two_day_total_var = tk.DoubleVar(value=values[8])
        two_day_total_entry = tk.Entry(form_frame, textvariable=two_day_total_var, width=20, state='readonly')
        two_day_total_entry.grid(row=4, column=1, pady=5)
        
        # 椋庨櫓鎸囨暟
        tk.Label(form_frame, text="风险指数:").grid(row=4, column=2, sticky=tk.W, pady=5)
        risk_index_var = tk.DoubleVar(value=values[9])
        risk_index_entry = tk.Entry(form_frame, textvariable=risk_index_var, width=20)
        risk_index_entry.grid(row=4, column=3, pady=5)
        
        # 榛忔恫
        tk.Label(form_frame, text="黏液:").grid(row=5, column=0, sticky=tk.W, pady=5)
        mucus_var = tk.IntVar(value=1 if values[10] == "是" else 0)
        mucus_check = tk.Checkbutton(form_frame, variable=mucus_var)
        mucus_check.grid(row=5, column=1, pady=5)
        
        # 鍛曞悙
        tk.Label(form_frame, text="呕吐:").grid(row=5, column=2, sticky=tk.W, pady=5)
        vomiting_var = tk.StringVar(value=values[11])
        vomiting_entry = tk.Entry(form_frame, textvariable=vomiting_var, width=20)
        vomiting_entry.grid(row=5, column=3, pady=5)
        
        # 3350鍓傞噺
        tk.Label(form_frame, text="3350剂量(g):").grid(row=6, column=0, sticky=tk.W, pady=5)
        dose_3350_var = tk.DoubleVar(value=values[12])
        dose_3350_entry = tk.Entry(form_frame, textvariable=dose_3350_var, width=20)
        dose_3350_entry.grid(row=6, column=1, pady=5)
        
        # 楸兼补
        tk.Label(form_frame, text="鱼油(ml):").grid(row=6, column=2, sticky=tk.W, pady=5)
        fish_oil_var = tk.DoubleVar(value=values[13])
        fish_oil_entry = tk.Entry(form_frame, textvariable=fish_oil_var, width=20)
        fish_oil_entry.grid(row=6, column=3, pady=5)
        
        # 瑗挎矙蹇呭埄
        tk.Label(form_frame, text="西沙必利(mg):").grid(row=7, column=0, sticky=tk.W, pady=5)
        cisapride_var = tk.DoubleVar(value=values[14])
        cisapride_entry = tk.Entry(form_frame, textvariable=cisapride_var, width=20)
        cisapride_entry.grid(row=7, column=1, pady=5)
        
        # 澶囨敞
        tk.Label(form_frame, text="备注:").grid(row=8, column=0, sticky=tk.NW, pady=5)
        notes_var = tk.StringVar(value=values[15])
        notes_text = tk.Text(form_frame, height=5, width=40)
        notes_text.insert(1.0, values[15])
        notes_text.grid(row=8, column=1, columnspan=3, pady=5)

        # 未排便选项（根据当前记录自动判断）
        has_defecation = bool(str(values[2]).strip() and str(values[4]).strip())
        has_defecation_var = tk.IntVar(value=1 if has_defecation else 0)
        has_defecation_check = tk.Checkbutton(form_frame, text="已排便", variable=has_defecation_var)
        has_defecation_check.grid(row=9, column=0, sticky=tk.W, pady=5)

        def toggle_defecation_fields():
            enabled = has_defecation_var.get() == 1
            state = "normal" if enabled else "disabled"

            time_entry.config(state=state)
            hardness_combo.config(state=state)
            amount_entry.config(state=state)
            single_score_entry.config(state=state)
            risk_index_entry.config(state=state)
            mucus_check.config(state=state)
            vomiting_entry.config(state=state)

            if not enabled:
                time_var.set("")
                interval_var.set(0)
                hardness_var.set("")
                amount_var.set("")
                single_score_var.set(0)
                risk_index_var.set(0)
                mucus_var.set(0)
                vomiting_var.set("")
            else:
                if not time_var.get():
                    time_var.set(datetime.now().strftime("%H:%M:%S"))
                if not hardness_var.get():
                    hardness_var.set("正常")
                interval_var.set(self._calculate_interval_by_datetime(date_var.get(), time_var.get(), exclude_id=record_id))

        has_defecation_check.config(command=toggle_defecation_fields)
        if not has_defecation:
            toggle_defecation_fields()
        else:
            interval_var.set(self._calculate_interval_by_datetime(date_var.get(), time_var.get(), exclude_id=record_id))

        def recalc_interval_live(*_):
            if has_defecation_var.get() == 1:
                interval_var.set(self._calculate_interval_by_datetime(date_var.get(), time_var.get(), exclude_id=record_id))
            else:
                interval_var.set(0)

        date_var.trace_add("write", recalc_interval_live)
        time_var.trace_add("write", recalc_interval_live)
        
        # 鎸夐挳鍖哄煙
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)

        def update_record():
            try:
                if has_defecation_var.get() == 1:
                    recalculated_interval = self._calculate_interval_by_datetime(
                        date_var.get(),
                        time_var.get(),
                        exclude_id=record_id,
                    )
                    interval_var.set(recalculated_interval)

                    record = {
                        'date': date_var.get(),
                        'time': time_var.get(),
                        'interval_hours': recalculated_interval,
                        'hardness': hardness_var.get(),
                        'amount': amount_var.get(),
                        'single_score': single_score_var.get(),
                        'daily_total': 0,
                        'two_day_total': 0,
                        'risk_index': risk_index_var.get(),
                        'mucus': mucus_var.get(),
                        'vomiting': vomiting_var.get(),
                        'dose_3350': dose_3350_var.get(),
                        'fish_oil': fish_oil_var.get(),
                        'cisapride': cisapride_var.get(),
                        'notes': notes_text.get(1.0, tk.END).strip()
                    }
                else:
                    interval_var.set(0)
                    record = {
                        'date': date_var.get(),
                        'time': '',
                        'interval_hours': 0,
                        'hardness': '',
                        'amount': '',
                        'single_score': 0,
                        'daily_total': 0,
                        'two_day_total': 0,
                        'risk_index': 0,
                        'mucus': 0,
                        'vomiting': '',
                        'dose_3350': dose_3350_var.get(),
                        'fish_oil': fish_oil_var.get(),
                        'cisapride': cisapride_var.get(),
                        'notes': notes_text.get(1.0, tk.END).strip()
                    }
                
                if self.record_model.update(record_id, record):
                    self.record_model.recalculate_totals()
                    print("记录更新成功")
                    self.load_records()
                    dialog.destroy()
                else:
                    print("记录更新失败")
            except Exception as e:
                print(f"更新记录错误: {e}")
        
        save_button = tk.Button(button_frame, text="保存", command=update_record)
        save_button.pack(side=tk.LEFT, padx=10)
        
        cancel_button = tk.Button(button_frame, text="取消", command=dialog.destroy)
        cancel_button.pack(side=tk.LEFT, padx=10)
    
    def delete_record(self):
        """删除记录"""
        selected_item = self.tree.selection()
        if not selected_item:
            print("请选择要删除的记录")
            return
        
        item = self.tree.item(selected_item[0])
        record_id = item["values"][0]
        
        # 杞崲record_id涓烘暣鏁?
        try:
            record_id = int(record_id)
        except ValueError:
            print(f"无效的记录ID: {record_id}")
            return
        
        # 纭鍒犻櫎
        confirm_dialog = tk.Toplevel(self)
        confirm_dialog.title("确认删除")
        confirm_dialog.geometry("300x100")
        
        tk.Label(confirm_dialog, text="确定要删除这条记录吗？").pack(pady=20)
        
        button_frame = tk.Frame(confirm_dialog)
        button_frame.pack()
        
        def confirm_delete():
            try:
                if self.record_model.delete(record_id):
                    self.record_model.recalculate_totals()
                    print("记录删除成功")
                    self.load_records()
                    confirm_dialog.destroy()
                else:
                    print("记录删除失败")
            except Exception as e:
                print(f"删除记录错误: {e}")
        
        delete_button = tk.Button(button_frame, text="删除", command=confirm_delete)
        delete_button.pack(side=tk.LEFT, padx=10)
        
        cancel_button = tk.Button(button_frame, text="取消", command=confirm_dialog.destroy)
        cancel_button.pack(side=tk.LEFT, padx=10)
    
    def show_analysis(self):
        """显示分析窗口"""
        if not MATPLOTLIB_AVAILABLE:
            messagebox.showerror("分析不可用", "未安装 matplotlib，无法显示趋势分析图。")
            return

        records = self.record_model.get_all()
        if not records:
            messagebox.showinfo("提示", "暂无可分析的数据。")
            return

        def to_float(value, default=0.0):
            try:
                return float(value) if value is not None else default
            except Exception:
                return default

        def safe_date(date_text):
            try:
                return datetime.strptime(str(date_text).strip(), "%Y-%m-%d").date()
            except Exception:
                return None

        valid_dates = []
        for r in records:
            d = safe_date(r[1])
            if d:
                valid_dates.append(d)

        if not valid_dates:
            messagebox.showinfo("提示", "暂无可分析的数据。")
            return

        start_date = min(valid_dates)
        end_date = max(valid_dates)

        daily_poop_total = {}
        daily_has_defecation = {}
        daily_intervals = {}

        day = start_date
        while day <= end_date:
            daily_poop_total[day] = 0.0
            daily_has_defecation[day] = False
            daily_intervals[day] = []
            day += timedelta(days=1)

        for r in records:
            d = safe_date(r[1])
            if not d:
                continue

            hardness = str(r[4] or "").strip()
            single_score = to_float(r[6], 0.0)
            interval_hours = to_float(r[3], 0.0)

            if hardness:
                daily_has_defecation[d] = True
                daily_poop_total[d] += single_score
                if interval_hours > 0:
                    daily_intervals[d].append(interval_hours)

        # 按自然周（周一-周日）聚合
        weekly_stats = {}
        for d in sorted(daily_poop_total.keys()):
            week_start = d - timedelta(days=d.weekday())
            bucket = weekly_stats.setdefault(
                week_start,
                {
                    "days": 0,
                    "poop_total": 0.0,
                    "interval_values": [],
                    "no_defecation_days": 0,
                },
            )
            bucket["days"] += 1
            bucket["poop_total"] += daily_poop_total[d]
            bucket["interval_values"].extend(daily_intervals[d])
            if not daily_has_defecation[d]:
                bucket["no_defecation_days"] += 1

        weeks = sorted(weekly_stats.keys())
        week_labels = [
            f"{w.strftime('%Y-%m-%d')}~{(w + timedelta(days=6)).strftime('%m-%d')}"
            for w in weeks
        ]
        weekly_avg_poop = [
            round(weekly_stats[w]["poop_total"] / weekly_stats[w]["days"], 2) if weekly_stats[w]["days"] else 0.0
            for w in weeks
        ]
        weekly_avg_interval = []
        weekly_no_defecation_days = [weekly_stats[w]["no_defecation_days"] for w in weeks]
        for w in weeks:
            values = weekly_stats[w]["interval_values"]
            weekly_avg_interval.append(round(sum(values) / len(values), 2) if values else 0.0)

        fig = plt.Figure(figsize=(12, 10), dpi=100)
        ax1 = fig.add_subplot(311)
        ax2 = fig.add_subplot(312)
        ax3 = fig.add_subplot(313)

        # 每周日均排便量
        ax1.plot(week_labels, weekly_avg_poop, marker="o", color="#1f77b4")
        ax1.set_title("每周日均排便量")
        ax1.set_xlabel("周")
        ax1.set_ylabel("日均排便量")
        ax1.tick_params(axis="x", rotation=45)
        ax1.grid(alpha=0.3)

        # 每周日均排便间隔（按当周有效间隔均值）
        ax2.plot(week_labels, weekly_avg_interval, marker="o", color="#d62728")
        ax2.set_title("每周日均排便间隔")
        ax2.set_xlabel("周")
        ax2.set_ylabel("间隔(小时)")
        ax2.tick_params(axis="x", rotation=45)
        ax2.grid(alpha=0.3)

        # 每周未排便天数
        ax3.bar(week_labels, weekly_no_defecation_days, color="#2ca02c")
        ax3.set_title("每周未排便天数")
        ax3.set_xlabel("周")
        ax3.set_ylabel("天数")
        ax3.tick_params(axis="x", rotation=45)
        ax3.grid(alpha=0.3, axis="y")

        fig.tight_layout()

        win = tk.Toplevel(self)
        win.title("趋势分析")
        win.geometry("1200x800")
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def export_data(self):
        """导出数据"""
        print("导出数据")
    
    def import_data(self):
        """导入Excel数据"""
        if not PANDAS_AVAILABLE:
            # 鏄剧ず閿欒娑堟伅
            error_dialog = tk.Toplevel(self)
            error_dialog.title("导入错误")
            error_dialog.geometry("300x150")
            tk.Label(error_dialog, text="pandas库未安装，无法导入Excel数据！").pack(pady=20)
            tk.Label(error_dialog, text="请运行: pip install pandas openpyxl").pack(pady=5)
            tk.Button(error_dialog, text="确定", command=error_dialog.destroy).pack()
            return
        
        file_path = filedialog.askopenfilename(
            title="选择Excel文件",
            filetypes=[("Excel files", "*.xlsx;*.xls")]
        )
        
        if not file_path:
            return
        
        try:
            # 璇诲彇Excel鏂囦欢
            df = pd.read_excel(file_path)
            print(f"成功读取Excel文件，共{len(df)}条记录")
            print(f"列名: {list(df.columns)}")
            
            # 閬嶅巻鏁版嵁骞跺鍏?
            imported_count = 0
            for index, row in df.iterrows():
                # 鏋勫缓璁板綍
                # 澶勭悊鏃ユ湡
                date_val = row.get('日期')
                if pd.notna(date_val):
                    date_str = str(date_val)
                    # 澶勭悊鍙兘鐨勬棩鏈熸牸寮?
                    if isinstance(date_val, pd.Timestamp):
                        date_str = date_val.strftime('%Y-%m-%d')
                else:
                    date_str = date.today().strftime('%Y-%m-%d')
                
                # 澶勭悊鏃堕棿
                time_val = row.get('时间')
                if pd.notna(time_val):
                    time_str = str(time_val)
                    # 澶勭悊鍙兘鐨勬椂闂存牸寮?
                    if isinstance(time_val, pd.Timestamp):
                        time_str = time_val.strftime('%H:%M:%S')
                else:
                    time_str = datetime.now().strftime('%H:%M:%S')
                
                # 澶勭悊闂撮殧(灏忔椂)
                interval_val = row.get('间隔(小时)')
                if pd.notna(interval_val) and interval_val != 'nan':
                    try:
                        interval_hours = float(interval_val)
                    except:
                        interval_hours = 0.0
                else:
                    interval_hours = 0.0
                
                # 澶勭悊纭害
                hardness_val = row.get('硬度')
                if pd.notna(hardness_val) and hardness_val != 'nan':
                    hardness = str(hardness_val)
                else:
                    hardness = '正常'
                
                # 澶勭悊閲?
                amount_val = row.get('量')
                if pd.notna(amount_val) and amount_val != 'nan':
                    amount = str(amount_val)
                else:
                    amount = ''
                
                # 澶勭悊鍗曟璇勫垎
                single_score_val = row.get('单次评分')
                if pd.notna(single_score_val) and single_score_val != 'nan':
                    try:
                        single_score = float(single_score_val)
                    except:
                        single_score = 1.0
                else:
                    single_score = 1.0
                
                # 澶勭悊褰撴棩鎬婚噺
                daily_total_val = row.get('当日总量')
                if pd.notna(daily_total_val) and daily_total_val != 'nan':
                    try:
                        daily_total = float(daily_total_val)
                    except:
                        daily_total = 1.0
                else:
                    daily_total = 1.0
                
                # 澶勭悊杩?鏃ユ€婚噺 (澶勭悊绌烘牸鎯呭喌)
                two_day_total_val = row.get('近2日总量')
                if pd.isna(two_day_total_val):
                    two_day_total_val = row.get('近2 日总量')
                if pd.notna(two_day_total_val) and two_day_total_val != 'nan':
                    try:
                        two_day_total = float(two_day_total_val)
                    except:
                        two_day_total = 1.0
                else:
                    two_day_total = 1.0
                
                # 澶勭悊椋庨櫓鎸囨暟
                risk_index_val = row.get('风险指数')
                if pd.notna(risk_index_val) and risk_index_val != 'nan':
                    try:
                        risk_index = float(risk_index_val)
                    except:
                        risk_index = 0.0
                else:
                    risk_index = 0.0
                
                # 澶勭悊榛忔恫 (杞崲鏄?鍚︿负1/0)
                mucus_val = row.get('黏液')
                if pd.notna(mucus_val):
                    mucus_str = str(mucus_val)
                    if mucus_str in ['是', '1', 'True', 'true']:
                        mucus = 1
                    else:
                        mucus = 0
                else:
                    mucus = 0
                
                # 澶勭悊鍛曞悙
                vomiting_val = row.get('呕吐')
                if pd.notna(vomiting_val) and vomiting_val != 'nan':
                    vomiting = str(vomiting_val)
                else:
                    vomiting = ''
                
                # 澶勭悊3350鍓傞噺
                dose_3350_val = row.get('3350剂量')
                if pd.notna(dose_3350_val) and dose_3350_val != 'nan':
                    try:
                        dose_3350 = float(dose_3350_val)
                    except:
                        dose_3350 = 0.0
                else:
                    dose_3350 = 0.0
                
                # 澶勭悊楸兼补
                fish_oil_val = row.get('鱼油')
                if pd.notna(fish_oil_val) and fish_oil_val != 'nan':
                    try:
                        fish_oil = float(fish_oil_val)
                    except:
                        fish_oil = 0.0
                else:
                    fish_oil = 0.0
                
                # 澶勭悊瑗挎矙蹇呭埄
                cisapride_val = row.get('西沙必利')
                if pd.notna(cisapride_val) and cisapride_val != 'nan':
                    try:
                        cisapride = float(cisapride_val)
                    except:
                        cisapride = 0.0
                else:
                    cisapride = 0.0
                
                # 澶勭悊澶囨敞
                notes_val = row.get('备注')
                if pd.notna(notes_val):
                    notes = str(notes_val)
                else:
                    notes = ''
                
                record = {
                    'date': date_str,
                    'time': time_str,
                    'interval_hours': interval_hours,
                    'hardness': hardness,
                    'amount': amount,
                    'single_score': single_score,
                    'daily_total': daily_total,
                    'two_day_total': two_day_total,
                    'risk_index': risk_index,
                    'mucus': mucus,
                    'vomiting': vomiting,
                    'dose_3350': dose_3350,
                    'fish_oil': fish_oil,
                    'cisapride': cisapride,
                    'notes': notes
                }
                
                # 鎻掑叆璁板綍
                if self.record_model.create(record):
                    imported_count += 1
            
            print(f"成功导入{imported_count}条记录")
            self.record_model.recalculate_totals()
            # 閲嶆柊鍔犺浇璁板綍
            self.load_records()
            
            # 鏄剧ず瀵煎叆鎴愬姛娑堟伅
            success_dialog = tk.Toplevel(self)
            success_dialog.title("导入成功")
            success_dialog.geometry("300x100")
            tk.Label(success_dialog, text=f"成功导入{imported_count}条记录！").pack(pady=20)
            tk.Button(success_dialog, text="确定", command=success_dialog.destroy).pack()
            
        except Exception as e:
            print(f"导入数据错误: {e}")
            # 鏄剧ず閿欒娑堟伅
            error_dialog = tk.Toplevel(self)
            error_dialog.title("导入错误")
            error_dialog.geometry("300x100")
            tk.Label(error_dialog, text=f"导入失败: {str(e)}").pack(pady=20)
            tk.Button(error_dialog, text="确定", command=error_dialog.destroy).pack()

if __name__ == "__main__":
    try:
        app = MainWindow()
        app.mainloop()
    except Exception as e:
        print(f"应用程序错误: {e}")
        import traceback
        traceback.print_exc()


