from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
    QDateEdit, QPushButton, QWidget, QTabWidget
)
from PyQt5.QtCore import Qt, QDate
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from models import DefecationRecord
import numpy as np

class AnalysisWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("排便趋势分析")
        self.setGeometry(200, 100, 1000, 800)
        
        self.record_model = DefecationRecord()
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        
        # 筛选区域
        filter_layout = QHBoxLayout()
        layout.addLayout(filter_layout)
        
        # 日期范围选择
        start_date_label = QLabel("开始日期:")
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setDate(QDate.currentDate().addDays(-30))
        self.start_date_edit.setCalendarPopup(True)
        
        end_date_label = QLabel("结束日期:")
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.setCalendarPopup(True)
        
        # 分析类型选择
        analysis_label = QLabel("分析类型:")
        self.analysis_combo = QComboBox()
        self.analysis_combo.addItems(["排便趋势", "用药效果"])
        
        # 应用按钮
        apply_button = QPushButton("应用")
        apply_button.clicked.connect(self.update_analysis)
        
        filter_layout.addWidget(start_date_label)
        filter_layout.addWidget(self.start_date_edit)
        filter_layout.addWidget(end_date_label)
        filter_layout.addWidget(self.end_date_edit)
        filter_layout.addWidget(analysis_label)
        filter_layout.addWidget(self.analysis_combo)
        filter_layout.addWidget(apply_button)
        
        # 标签页
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # 排便趋势标签页
        self.trend_tab = QWidget()
        self.trend_layout = QVBoxLayout(self.trend_tab)
        self.tab_widget.addTab(self.trend_tab, "排便趋势")
        
        # 用药效果标签页
        self.medication_tab = QWidget()
        self.medication_layout = QVBoxLayout(self.medication_tab)
        self.tab_widget.addTab(self.medication_tab, "用药效果")
        
        # 初始化图表
        self.init_trend_charts()
        self.init_medication_charts()
        self.update_analysis()
    
    def init_trend_charts(self):
        """初始化排便趋势图表"""
        # 时间间隔图表
        self.interval_fig, self.interval_ax = plt.subplots(figsize=(10, 4))
        self.interval_canvas = FigureCanvas(self.interval_fig)
        self.trend_layout.addWidget(QLabel("排便时间间隔趋势"))
        self.trend_layout.addWidget(self.interval_canvas)
        
        # 硬度趋势图表
        self.hardness_fig, self.hardness_ax = plt.subplots(figsize=(10, 4))
        self.hardness_canvas = FigureCanvas(self.hardness_fig)
        self.trend_layout.addWidget(QLabel("排便硬度趋势"))
        self.trend_layout.addWidget(self.hardness_canvas)
        
        # 风险指数图表
        self.risk_fig, self.risk_ax = plt.subplots(figsize=(10, 4))
        self.risk_canvas = FigureCanvas(self.risk_fig)
        self.trend_layout.addWidget(QLabel("风险指数趋势"))
        self.trend_layout.addWidget(self.risk_canvas)
    
    def init_medication_charts(self):
        """初始化用药效果图表"""
        # 3350剂量与排便间隔关系
        self.dose_3350_fig, self.dose_3350_ax = plt.subplots(figsize=(10, 4))
        self.dose_3350_canvas = FigureCanvas(self.dose_3350_fig)
        self.medication_layout.addWidget(QLabel("3350剂量与排便间隔关系"))
        self.medication_layout.addWidget(self.dose_3350_canvas)
        
        # 西沙必利剂量与排便间隔关系
        self.cisapride_fig, self.cisapride_ax = plt.subplots(figsize=(10, 4))
        self.cisapride_canvas = FigureCanvas(self.cisapride_fig)
        self.medication_layout.addWidget(QLabel("西沙必利剂量与排便间隔关系"))
        self.medication_layout.addWidget(self.cisapride_canvas)
    
    def update_analysis(self):
        """更新分析图表"""
        start_date = self.start_date_edit.date().toString("yyyy-MM-dd")
        end_date = self.end_date_edit.date().toString("yyyy-MM-dd")
        
        records = self.record_model.get_by_date_range(start_date, end_date)
        
        if not records:
            return
        
        # 提取数据
        dates = [record[1] for record in records]
        times = [record[2] for record in records]
        intervals = [record[3] for record in records]
        hardness = [record[4] for record in records]
        risk_index = [record[9] for record in records]
        dose_3350 = [record[12] for record in records]
        cisapride = [record[14] for record in records]
        
        # 转换硬度为数值
        hardness_values = []
        for h in hardness:
            if h == "偏硬":
                hardness_values.append(1)
            elif h == "正常":
                hardness_values.append(2)
            else:  # 偏软
                hardness_values.append(3)
        
        # 更新排便趋势图表
        self.update_trend_charts(dates, intervals, hardness_values, risk_index)
        
        # 更新用药效果图表
        self.update_medication_charts(dose_3350, cisapride, intervals)
    
    def update_trend_charts(self, dates, intervals, hardness_values, risk_index):
        """更新排便趋势图表"""
        # 时间间隔图表
        self.interval_ax.clear()
        self.interval_ax.plot(dates, intervals, 'o-', label='时间间隔(小时)')
        self.interval_ax.set_title('排便时间间隔趋势')
        self.interval_ax.set_xlabel('日期')
        self.interval_ax.set_ylabel('时间间隔(小时)')
        self.interval_ax.tick_params(axis='x', rotation=45)
        self.interval_ax.grid(True)
        self.interval_ax.legend()
        self.interval_fig.tight_layout()
        self.interval_canvas.draw()
        
        # 硬度趋势图表
        self.hardness_ax.clear()
        self.hardness_ax.plot(dates, hardness_values, 'o-', label='硬度')
        self.hardness_ax.set_title('排便硬度趋势')
        self.hardness_ax.set_xlabel('日期')
        self.hardness_ax.set_ylabel('硬度(1=偏硬, 2=正常, 3=偏软)')
        self.hardness_ax.tick_params(axis='x', rotation=45)
        self.hardness_ax.grid(True)
        self.hardness_ax.legend()
        self.hardness_fig.tight_layout()
        self.hardness_canvas.draw()
        
        # 风险指数图表
        self.risk_ax.clear()
        self.risk_ax.plot(dates, risk_index, 'o-', label='风险指数')
        self.risk_ax.set_title('风险指数趋势')
        self.risk_ax.set_xlabel('日期')
        self.risk_ax.set_ylabel('风险指数')
        self.risk_ax.tick_params(axis='x', rotation=45)
        self.risk_ax.grid(True)
        self.risk_ax.legend()
        self.risk_fig.tight_layout()
        self.risk_canvas.draw()
    
    def update_medication_charts(self, dose_3350, cisapride, intervals):
        """更新用药效果图表"""
        # 3350剂量与排便间隔关系
        self.dose_3350_ax.clear()
        self.dose_3350_ax.scatter(dose_3350, intervals)
        self.dose_3350_ax.set_title('3350剂量与排便间隔关系')
        self.dose_3350_ax.set_xlabel('3350剂量(g)')
        self.dose_3350_ax.set_ylabel('排便间隔(小时)')
        self.dose_3350_ax.grid(True)
        
        # 线性回归
        if len(dose_3350) > 1:
            x = np.array(dose_3350)
            y = np.array(intervals)
            coefficients = np.polyfit(x, y, 1)
            polynomial = np.poly1d(coefficients)
            x_range = np.linspace(min(x), max(x), 100)
            self.dose_3350_ax.plot(x_range, polynomial(x_range), 'r-')
        
        self.dose_3350_fig.tight_layout()
        self.dose_3350_canvas.draw()
        
        # 西沙必利剂量与排便间隔关系
        self.cisapride_ax.clear()
        self.cisapride_ax.scatter(cisapride, intervals)
        self.cisapride_ax.set_title('西沙必利剂量与排便间隔关系')
        self.cisapride_ax.set_xlabel('西沙必利剂量(mg)')
        self.cisapride_ax.set_ylabel('排便间隔(小时)')
        self.cisapride_ax.grid(True)
        
        # 线性回归
        if len(cisapride) > 1:
            x = np.array(cisapride)
            y = np.array(intervals)
            coefficients = np.polyfit(x, y, 1)
            polynomial = np.poly1d(coefficients)
            x_range = np.linspace(min(x), max(x), 100)
            self.cisapride_ax.plot(x_range, polynomial(x_range), 'r-')
        
        self.cisapride_fig.tight_layout()
        self.cisapride_canvas.draw()
