from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, 
    QDateEdit, QPushButton, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt, QDate
import json
import markdown
import openpyxl
from models import DefecationRecord
from datetime import datetime

class ExportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("导出数据")
        self.setGeometry(200, 200, 500, 300)
        
        self.record_model = DefecationRecord()
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        
        # 导出格式选择
        format_layout = QHBoxLayout()
        layout.addLayout(format_layout)
        
        format_label = QLabel("导出格式:")
        self.format_combo = QComboBox()
        self.format_combo.addItems(["JSON", "Markdown", "Excel"])
        
        format_layout.addWidget(format_label)
        format_layout.addWidget(self.format_combo)
        
        # 日期范围选择
        date_layout = QHBoxLayout()
        layout.addLayout(date_layout)
        
        start_date_label = QLabel("开始日期:")
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setDate(QDate.currentDate().addDays(-30))
        self.start_date_edit.setCalendarPopup(True)
        
        end_date_label = QLabel("结束日期:")
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.setCalendarPopup(True)
        
        date_layout.addWidget(start_date_label)
        date_layout.addWidget(self.start_date_edit)
        date_layout.addWidget(end_date_label)
        date_layout.addWidget(self.end_date_edit)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        layout.addLayout(button_layout)
        
        export_button = QPushButton("导出")
        export_button.clicked.connect(self.export_data)
        
        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(export_button)
        button_layout.addWidget(cancel_button)
    
    def export_data(self):
        """导出数据"""
        start_date = self.start_date_edit.date().toString("yyyy-MM-dd")
        end_date = self.end_date_edit.date().toString("yyyy-MM-dd")
        export_format = self.format_combo.currentText()
        
        # 获取数据
        records = self.record_model.get_by_date_range(start_date, end_date)
        
        if not records:
            QMessageBox.warning(self, "警告", "所选日期范围内没有数据")
            return
        
        # 选择保存路径
        if export_format == "JSON":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存JSON文件", "", "JSON文件 (*.json)"
            )
            if file_path:
                self.export_to_json(records, file_path)
        elif export_format == "Markdown":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存Markdown文件", "", "Markdown文件 (*.md)"
            )
            if file_path:
                self.export_to_markdown(records, file_path)
        elif export_format == "Excel":
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存Excel文件", "", "Excel文件 (*.xlsx)"
            )
            if file_path:
                self.export_to_excel(records, file_path)
    
    def export_to_json(self, records, file_path):
        """导出为JSON格式"""
        try:
            # 转换记录为字典列表
            data = []
            for record in records:
                data.append({
                    "id": record[0],
                    "date": record[1],
                    "time": record[2],
                    "interval_hours": record[3],
                    "hardness": record[4],
                    "amount": record[5],
                    "single_score": record[6],
                    "daily_total": record[7],
                    "two_day_total": record[8],
                    "risk_index": record[9],
                    "mucus": bool(record[10]),
                    "vomiting": record[11],
                    "dose_3350": record[12],
                    "fish_oil": record[13],
                    "cisapride": record[14],
                    "notes": record[15]
                })
            
            # 写入JSON文件
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            QMessageBox.information(self, "成功", f"数据已导出到 {file_path}")
        except Exception as e:
            QMessageBox.error(self, "错误", f"导出失败: {str(e)}")
    
    def export_to_markdown(self, records, file_path):
        """导出为Markdown格式"""
        try:
            # 生成Markdown内容
            content = f"# 猫排便记录\n\n"
            content += f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            content += "| ID | 日期 | 时间 | 间隔(小时) | 硬度 | 量 | 单次评分 | 当日总量 | 近2日总量 | 风险指数 | 黏液 | 呕吐 | 3350剂量 | 鱼油 | 西沙必利 | 备注 |\n"
            content += "|----|------|------|------------|------|----|----------|----------|------------|----------|------|------|----------|------|----------|------|\n"
            
            for record in records:
                mucus = "是" if record[10] else "否"
                content += f"| {record[0]} | {record[1]} | {record[2]} | {record[3]} | {record[4]} | {record[5]} | {record[6]} | {record[7]} | {record[8]} | {record[9]} | {mucus} | {record[11]} | {record[12]} | {record[13]} | {record[14]} | {record[15]} |\n"
            
            # 写入Markdown文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            QMessageBox.information(self, "成功", f"数据已导出到 {file_path}")
        except Exception as e:
            QMessageBox.error(self, "错误", f"导出失败: {str(e)}")
    
    def export_to_excel(self, records, file_path):
        """导出为Excel格式"""
        try:
            # 创建Excel工作簿
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "排便记录"
            
            # 写入表头
            headers = ["ID", "日期", "时间", "间隔(小时)", "硬度", "量", 
                      "单次评分", "当日总量", "近2日总量", "风险指数", 
                      "黏液", "呕吐", "3350剂量", "鱼油", "西沙必利", "备注"]
            ws.append(headers)
            
            # 写入数据
            for record in records:
                mucus = "是" if record[10] else "否"
                row = [
                    record[0], record[1], record[2], record[3], record[4], record[5],
                    record[6], record[7], record[8], record[9], mucus, record[11],
                    record[12], record[13], record[14], record[15]
                ]
                ws.append(row)
            
            # 调整列宽
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # 保存Excel文件
            wb.save(file_path)
            
            QMessageBox.information(self, "成功", f"数据已导出到 {file_path}")
        except Exception as e:
            QMessageBox.error(self, "错误", f"导出失败: {str(e)}")
