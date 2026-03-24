from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
    QTableWidgetItem, QPushButton, QMenuBar, QMenu, QAction, QMessageBox,
    QDateEdit, QLabel, QComboBox, QLineEdit
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from datetime import datetime
from models import DefecationRecord
from ui.input_dialog import InputDialog
from ui.analysis_window import AnalysisWindow
from ui.export_dialog import ExportDialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("猫排便记录管理系统")
        self.setGeometry(100, 100, 1200, 800)
        
        self.record_model = DefecationRecord()
        self.init_ui()
        self.load_records()
    
    def init_ui(self):
        """初始化界面"""
        # 创建菜单栏
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        export_action = QAction("导出数据", self)
        export_action.triggered.connect(self.export_data)
        file_menu.addAction(export_action)
        
        # 操作菜单
        action_menu = menubar.addMenu("操作")
        add_action = QAction("添加记录", self)
        add_action.triggered.connect(self.add_record)
        action_menu.addAction(add_action)
        
        # 分析菜单
        analysis_menu = menubar.addMenu("分析")
        trend_action = QAction("排便趋势分析", self)
        trend_action.triggered.connect(self.show_analysis)
        analysis_menu.addAction(trend_action)
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 筛选区域
        filter_layout = QHBoxLayout()
        main_layout.addLayout(filter_layout)
        
        # 日期筛选
        start_date_label = QLabel("开始日期:")
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setDate(QDate.currentDate().addDays(-30))
        self.start_date_edit.setCalendarPopup(True)
        
        end_date_label = QLabel("结束日期:")
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.setCalendarPopup(True)
        
        # 硬度筛选
        hardness_label = QLabel("硬度:")
        self.hardness_combo = QComboBox()
        self.hardness_combo.addItems(["全部", "偏硬", "正常", "偏软"])
        
        # 搜索按钮
        search_button = QPushButton("搜索")
        search_button.clicked.connect(self.search_records)
        
        filter_layout.addWidget(start_date_label)
        filter_layout.addWidget(self.start_date_edit)
        filter_layout.addWidget(end_date_label)
        filter_layout.addWidget(self.end_date_edit)
        filter_layout.addWidget(hardness_label)
        filter_layout.addWidget(self.hardness_combo)
        filter_layout.addWidget(search_button)
        
        # 数据表格
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(16)
        self.table_widget.setHorizontalHeaderLabels([
            "ID", "日期", "时间", "间隔(小时)", "硬度", "量", 
            "单次评分", "当日总量", "近2日总量", "风险指数", 
            "黏液", "呕吐", "3350剂量", "鱼油", "西沙必利", "备注"
        ])
        self.table_widget.setAlternatingRowColors(True)
        self.table_widget.setSelectionBehavior(QTableWidget.SelectRows)
        
        # 设置列宽
        self.table_widget.setColumnWidth(0, 50)
        self.table_widget.setColumnWidth(1, 100)
        self.table_widget.setColumnWidth(2, 100)
        self.table_widget.setColumnWidth(3, 100)
        self.table_widget.setColumnWidth(4, 80)
        self.table_widget.setColumnWidth(5, 150)
        self.table_widget.setColumnWidth(6, 80)
        self.table_widget.setColumnWidth(7, 80)
        self.table_widget.setColumnWidth(8, 80)
        self.table_widget.setColumnWidth(9, 80)
        self.table_widget.setColumnWidth(10, 60)
        self.table_widget.setColumnWidth(11, 60)
        self.table_widget.setColumnWidth(12, 80)
        self.table_widget.setColumnWidth(13, 60)
        self.table_widget.setColumnWidth(14, 80)
        self.table_widget.setColumnWidth(15, 200)
        
        main_layout.addWidget(self.table_widget)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)
        
        add_button = QPushButton("添加记录")
        add_button.clicked.connect(self.add_record)
        
        edit_button = QPushButton("编辑记录")
        edit_button.clicked.connect(self.edit_record)
        
        delete_button = QPushButton("删除记录")
        delete_button.clicked.connect(self.delete_record)
        
        refresh_button = QPushButton("刷新")
        refresh_button.clicked.connect(self.load_records)
        
        button_layout.addWidget(add_button)
        button_layout.addWidget(edit_button)
        button_layout.addWidget(delete_button)
        button_layout.addWidget(refresh_button)
    
    def load_records(self):
        """加载记录到表格"""
        records = self.record_model.get_all()
        self.table_widget.setRowCount(len(records))
        
        for row, record in enumerate(records):
            for col, value in enumerate(record):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.table_widget.setItem(row, col, item)
    
    def search_records(self):
        """搜索记录"""
        start_date = self.start_date_edit.date().toString("yyyy-MM-dd")
        end_date = self.end_date_edit.date().toString("yyyy-MM-dd")
        hardness = self.hardness_combo.currentText()
        
        records = self.record_model.get_by_date_range(start_date, end_date)
        
        # 过滤硬度
        if hardness != "全部":
            records = [r for r in records if r[4] == hardness]
        
        self.table_widget.setRowCount(len(records))
        
        for row, record in enumerate(records):
            for col, value in enumerate(record):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.table_widget.setItem(row, col, item)
    
    def add_record(self):
        """添加记录"""
        dialog = InputDialog(self)
        if dialog.exec_():
            record = dialog.get_record()
            if self.record_model.create(record):
                QMessageBox.information(self, "成功", "记录添加成功")
                self.load_records()
            else:
                QMessageBox.error(self, "错误", "记录添加失败")
    
    def edit_record(self):
        """编辑记录"""
        selected_row = self.table_widget.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "警告", "请选择要编辑的记录")
            return
        
        record_id = int(self.table_widget.item(selected_row, 0).text())
        record = {
            'date': self.table_widget.item(selected_row, 1).text(),
            'time': self.table_widget.item(selected_row, 2).text(),
            'interval_hours': float(self.table_widget.item(selected_row, 3).text()),
            'hardness': self.table_widget.item(selected_row, 4).text(),
            'amount': self.table_widget.item(selected_row, 5).text(),
            'single_score': float(self.table_widget.item(selected_row, 6).text()),
            'daily_total': float(self.table_widget.item(selected_row, 7).text()),
            'two_day_total': float(self.table_widget.item(selected_row, 8).text()),
            'risk_index': float(self.table_widget.item(selected_row, 9).text()),
            'mucus': int(self.table_widget.item(selected_row, 10).text()),
            'vomiting': self.table_widget.item(selected_row, 11).text(),
            'dose_3350': float(self.table_widget.item(selected_row, 12).text()),
            'fish_oil': float(self.table_widget.item(selected_row, 13).text()),
            'cisapride': float(self.table_widget.item(selected_row, 14).text()),
            'notes': self.table_widget.item(selected_row, 15).text()
        }
        
        dialog = InputDialog(self, record)
        if dialog.exec_():
            updated_record = dialog.get_record()
            if self.record_model.update(record_id, updated_record):
                QMessageBox.information(self, "成功", "记录更新成功")
                self.load_records()
            else:
                QMessageBox.error(self, "错误", "记录更新失败")
    
    def delete_record(self):
        """删除记录"""
        selected_row = self.table_widget.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "警告", "请选择要删除的记录")
            return
        
        if QMessageBox.question(self, "确认", "确定要删除这条记录吗？", 
                               QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            record_id = int(self.table_widget.item(selected_row, 0).text())
            if self.record_model.delete(record_id):
                QMessageBox.information(self, "成功", "记录删除成功")
                self.load_records()
            else:
                QMessageBox.error(self, "错误", "记录删除失败")
    
    def show_analysis(self):
        """显示分析窗口"""
        analysis_window = AnalysisWindow(self)
        analysis_window.show()
    
    def export_data(self):
        """导出数据"""
        dialog = ExportDialog(self)
        dialog.exec_()
