from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QComboBox, QDateEdit, QTimeEdit, QSpinBox, QDoubleSpinBox,
    QCheckBox, QTextEdit, QPushButton, QGridLayout, QMessageBox
)
from PyQt5.QtCore import Qt, QDate, QTime
from datetime import datetime
from models import DefecationRecord

class InputDialog(QDialog):
    def __init__(self, parent=None, record=None):
        super().__init__(parent)
        self.setWindowTitle("添加记录" if not record else "编辑记录")
        self.setGeometry(200, 200, 600, 500)
        
        self.record = record
        self.record_model = DefecationRecord()
        self.init_ui()
        self.calculate_interval()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        
        # 表单网格布局
        form_layout = QGridLayout()
        layout.addLayout(form_layout)
        
        # 日期
        form_layout.addWidget(QLabel("日期:"), 0, 0)
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        form_layout.addWidget(self.date_edit, 0, 1)
        
        # 时间
        form_layout.addWidget(QLabel("时间:"), 0, 2)
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        form_layout.addWidget(self.time_edit, 0, 3)
        
        # 间隔小时
        form_layout.addWidget(QLabel("间隔(小时):"), 1, 0)
        self.interval_edit = QDoubleSpinBox()
        self.interval_edit.setMinimum(0)
        self.interval_edit.setMaximum(1000)
        self.interval_edit.setDecimals(2)
        form_layout.addWidget(self.interval_edit, 1, 1)
        
        # 硬度
        form_layout.addWidget(QLabel("硬度:"), 1, 2)
        self.hardness_combo = QComboBox()
        self.hardness_combo.addItems(["偏硬", "正常", "偏软"])
        form_layout.addWidget(self.hardness_combo, 1, 3)
        
        # 量
        form_layout.addWidget(QLabel("量:"), 2, 0)
        self.amount_edit = QLineEdit()
        form_layout.addWidget(self.amount_edit, 2, 1, 1, 3)
        
        # 单次量评分
        form_layout.addWidget(QLabel("单次评分:"), 3, 0)
        self.single_score_edit = QDoubleSpinBox()
        self.single_score_edit.setMinimum(0)
        self.single_score_edit.setMaximum(2)
        self.single_score_edit.setDecimals(1)
        form_layout.addWidget(self.single_score_edit, 3, 1)
        
        # 当日总量
        form_layout.addWidget(QLabel("当日总量:"), 3, 2)
        self.daily_total_edit = QDoubleSpinBox()
        self.daily_total_edit.setMinimum(0)
        self.daily_total_edit.setMaximum(10)
        self.daily_total_edit.setDecimals(1)
        form_layout.addWidget(self.daily_total_edit, 3, 3)
        
        # 近2日总量
        form_layout.addWidget(QLabel("近2日总量:"), 4, 0)
        self.two_day_total_edit = QDoubleSpinBox()
        self.two_day_total_edit.setMinimum(0)
        self.two_day_total_edit.setMaximum(20)
        self.two_day_total_edit.setDecimals(1)
        form_layout.addWidget(self.two_day_total_edit, 4, 1)
        
        # 风险指数
        form_layout.addWidget(QLabel("风险指数:"), 4, 2)
        self.risk_index_edit = QDoubleSpinBox()
        self.risk_index_edit.setMinimum(-1)
        self.risk_index_edit.setMaximum(1)
        self.risk_index_edit.setDecimals(2)
        form_layout.addWidget(self.risk_index_edit, 4, 3)
        
        # 黏液
        form_layout.addWidget(QLabel("黏液:"), 5, 0)
        self.mucus_check = QCheckBox()
        form_layout.addWidget(self.mucus_check, 5, 1)
        
        # 呕吐
        form_layout.addWidget(QLabel("呕吐:"), 5, 2)
        self.vomiting_edit = QLineEdit()
        form_layout.addWidget(self.vomiting_edit, 5, 3)
        
        # 3350剂量
        form_layout.addWidget(QLabel("3350剂量(g):"), 6, 0)
        self.dose_3350_edit = QDoubleSpinBox()
        self.dose_3350_edit.setMinimum(0)
        self.dose_3350_edit.setMaximum(10)
        self.dose_3350_edit.setDecimals(2)
        form_layout.addWidget(self.dose_3350_edit, 6, 1)
        
        # 鱼油
        form_layout.addWidget(QLabel("鱼油(ml):"), 6, 2)
        self.fish_oil_edit = QDoubleSpinBox()
        self.fish_oil_edit.setMinimum(0)
        self.fish_oil_edit.setMaximum(10)
        self.fish_oil_edit.setDecimals(2)
        form_layout.addWidget(self.fish_oil_edit, 6, 3)
        
        # 西沙必利
        form_layout.addWidget(QLabel("西沙必利(mg):"), 7, 0)
        self.cisapride_edit = QDoubleSpinBox()
        self.cisapride_edit.setMinimum(0)
        self.cisapride_edit.setMaximum(10)
        self.cisapride_edit.setDecimals(2)
        form_layout.addWidget(self.cisapride_edit, 7, 1)
        
        # 备注
        form_layout.addWidget(QLabel("备注:"), 8, 0)
        self.notes_edit = QTextEdit()
        form_layout.addWidget(self.notes_edit, 8, 1, 1, 3)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        layout.addLayout(button_layout)
        
        ok_button = QPushButton("确定")
        ok_button.clicked.connect(self.accept)
        
        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        
        # 如果是编辑模式，填充现有数据
        if self.record:
            self.date_edit.setDate(QDate.fromString(self.record['date'], "yyyy-MM-dd"))
            self.time_edit.setTime(QTime.fromString(self.record['time'], "HH:mm:ss"))
            self.interval_edit.setValue(self.record['interval_hours'])
            self.hardness_combo.setCurrentText(self.record['hardness'])
            self.amount_edit.setText(self.record['amount'])
            self.single_score_edit.setValue(self.record['single_score'])
            self.daily_total_edit.setValue(self.record['daily_total'])
            self.two_day_total_edit.setValue(self.record['two_day_total'])
            self.risk_index_edit.setValue(self.record['risk_index'])
            self.mucus_check.setChecked(bool(self.record['mucus']))
            self.vomiting_edit.setText(self.record['vomiting'])
            self.dose_3350_edit.setValue(self.record['dose_3350'])
            self.fish_oil_edit.setValue(self.record['fish_oil'])
            self.cisapride_edit.setValue(self.record['cisapride'])
            self.notes_edit.setText(self.record['notes'])
    
    def calculate_interval(self):
        """计算时间间隔"""
        last_record = self.record_model.get_last_record()
        if last_record:
            last_date, last_time = last_record
            interval = self.record_model.calculate_interval(last_date, last_time)
            self.interval_edit.setValue(interval)
    
    def get_record(self):
        """获取记录数据"""
        return {
            'date': self.date_edit.date().toString("yyyy-MM-dd"),
            'time': self.time_edit.time().toString("HH:mm:ss"),
            'interval_hours': self.interval_edit.value(),
            'hardness': self.hardness_combo.currentText(),
            'amount': self.amount_edit.text(),
            'single_score': self.single_score_edit.value(),
            'daily_total': self.daily_total_edit.value(),
            'two_day_total': self.two_day_total_edit.value(),
            'risk_index': self.risk_index_edit.value(),
            'mucus': 1 if self.mucus_check.isChecked() else 0,
            'vomiting': self.vomiting_edit.text(),
            'dose_3350': self.dose_3350_edit.value(),
            'fish_oil': self.fish_oil_edit.value(),
            'cisapride': self.cisapride_edit.value(),
            'notes': self.notes_edit.toPlainText()
        }
