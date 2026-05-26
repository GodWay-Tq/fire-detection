# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QComboBox, QLineEdit, QFileDialog, QSplitter, QTextEdit
    from PyQt6.QtCore import Qt
    print("Detection history using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QComboBox, QLineEdit, QFileDialog, QSplitter, QTextEdit
        from PyQt5.QtCore import Qt
        print("Detection history using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        import sys
        sys.exit(1)
import json
import os
import csv
from datetime import datetime

class DetectionHistoryTab(QWidget):
    def __init__(self):
        super().__init__()
        self.history_data = []
        
        # 设置样式
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
            }
            QLabel {
                color: #ffffff;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0f3460;
                color: #ffffff;
                border: none;
                border-radius: 5px;
                padding: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #16213e;
            }
            QTableWidget {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
            }
            QHeaderView::section {
                background-color: #0f3460;
                color: #ffffff;
                padding: 8px;
            }
            QComboBox {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 6px;
            }
            QLineEdit {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 6px;
            }
            QTextEdit {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        
        # 创建布局
        main_layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("检测历史记录")
        title_label.setFont(self.font())
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        main_layout.addWidget(title_label)
        
        # 筛选和搜索布局
        filter_layout = QHBoxLayout()
        
        # 类型筛选
        type_label = QLabel("类型筛选:")
        filter_layout.addWidget(type_label)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["全部", "图片", "视频", "摄像头"])
        self.type_combo.currentTextChanged.connect(self.filter_history)
        filter_layout.addWidget(self.type_combo)
        
        # 搜索框
        search_label = QLabel("输入文件名或类型关键词:")
        filter_layout.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self.filter_history)
        filter_layout.addWidget(self.search_input)
        
        # 刷新按钮
        refresh_button = QPushButton("刷新")
        refresh_button.clicked.connect(self.load_history)
        filter_layout.addWidget(refresh_button)
        
        # 导出CSV按钮
        export_csv_button = QPushButton("导出 CSV")
        export_csv_button.clicked.connect(self.export_csv)
        filter_layout.addWidget(export_csv_button)
        
        # 清空历史按钮
        clear_button = QPushButton("清空历史")
        clear_button.setStyleSheet("background-color: #e63946; color: #ffffff;")
        clear_button.clicked.connect(self.clear_history)
        filter_layout.addWidget(clear_button)
        
        main_layout.addLayout(filter_layout)
        
        # 分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 历史记录表格
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels(["记录 ID", "检测时间", "类型", "文件/来源", "模型", "目标总数", "类别分布"])
        self.history_table.itemClicked.connect(self.show_record_details)
        splitter.addWidget(self.history_table)
        
        # 记录详情
        detail_widget = QWidget()
        detail_layout = QVBoxLayout()
        
        detail_label = QLabel("记录详情")
        detail_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        detail_layout.addWidget(detail_label)
        
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        detail_layout.addWidget(self.detail_text)
        
        detail_widget.setLayout(detail_layout)
        splitter.addWidget(detail_widget)
        
        # 设置分割器比例
        splitter.setSizes([800, 400])
        
        main_layout.addWidget(splitter)
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #4cc9f0;")
        main_layout.addWidget(self.status_label)
        
        self.setLayout(main_layout)
        
        # 加载历史记录
        self.load_history()
    
    def load_history(self):
        """加载历史记录（使用安全读取机制）"""
        try:
            from ui.safe_file_utils import safe_json_read, validate_history_data
            
            history_file = os.path.join("logs", "detection_history.json")
            
            # 使用安全读取（自动处理损坏文件）
            self.history_data, success, message = safe_json_read(history_file)
            
            if success:
                # 验证数据完整性
                is_valid, error_msg = validate_history_data(self.history_data)
                if not is_valid:
                    print(f"[WARNING] 数据校验失败: {error_msg}")
                    self.history_data = []
                    message = f"数据格式错误: {error_msg}"
            
            self.update_table()
            self.status_label.setText(message)
            
        except Exception as e:
            print(f"[ERROR] 加载历史记录异常: {e}")
            self.history_data = []
            self.update_table()
            self.status_label.setText(f"加载历史记录失败: {str(e)}")
    
    def update_table(self):
        """更新表格"""
        self.history_table.setRowCount(0)
        for i, record in enumerate(self.history_data):
            self.history_table.insertRow(i)
            self.history_table.setItem(i, 0, QTableWidgetItem(str(record.get("id", "-"))))
            self.history_table.setItem(i, 1, QTableWidgetItem(record.get("timestamp", "-")))
            self.history_table.setItem(i, 2, QTableWidgetItem(record.get("type", "-")))
            self.history_table.setItem(i, 3, QTableWidgetItem(record.get("source", "-")))
            self.history_table.setItem(i, 4, QTableWidgetItem(record.get("model", "-")))
            self.history_table.setItem(i, 5, QTableWidgetItem(str(record.get("target_count", 0))))
            
            # 格式化类别分布
            class_dist = record.get("class_distribution", {})
            dist_text = ", ".join([f"{k}:{v}" for k, v in class_dist.items()])
            self.history_table.setItem(i, 6, QTableWidgetItem(dist_text))
    
    def filter_history(self):
        """筛选历史记录"""
        filter_type = self.type_combo.currentText()
        search_text = self.search_input.text().lower()
        
        filtered_data = []
        for record in self.history_data:
            # 类型筛选
            if filter_type != "全部" and record.get("type") != filter_type:
                continue
            
            # 搜索筛选
            if search_text:
                source = record.get("source", "").lower()
                record_type = record.get("type", "").lower()
                if search_text not in source and search_text not in record_type:
                    continue
            
            filtered_data.append(record)
        
        # 更新表格
        self.history_table.setRowCount(0)
        for i, record in enumerate(filtered_data):
            self.history_table.insertRow(i)
            self.history_table.setItem(i, 0, QTableWidgetItem(str(record.get("id", "-"))))
            self.history_table.setItem(i, 1, QTableWidgetItem(record.get("timestamp", "-")))
            self.history_table.setItem(i, 2, QTableWidgetItem(record.get("type", "-")))
            self.history_table.setItem(i, 3, QTableWidgetItem(record.get("source", "-")))
            self.history_table.setItem(i, 4, QTableWidgetItem(record.get("model", "-")))
            self.history_table.setItem(i, 5, QTableWidgetItem(str(record.get("target_count", 0))))
            
            # 格式化类别分布
            class_dist = record.get("class_distribution", {})
            dist_text = ", ".join([f"{k}:{v}" for k, v in class_dist.items()])
            self.history_table.setItem(i, 6, QTableWidgetItem(dist_text))
        
        self.status_label.setText(f"共显示 {len(filtered_data)} 条检测记录")
    
    def show_record_details(self, item):
        """显示记录详情"""
        try:
            row = item.row()
            if 0 <= row < len(self.history_data):
                record = self.history_data[row]
                details = f"记录 ID: {record.get('id', '-')}\n"
                details += f"检测时间: {record.get('timestamp', '-')}\n"
                details += f"类型: {record.get('type', '-')}\n"
                details += f"文件/来源: {record.get('source', '-')}\n"
                details += f"模型: {record.get('model', '-')}\n"
                details += f"目标总数: {record.get('target_count', 0)}\n"
                details += "类别分布:\n"
                class_dist = record.get('class_distribution', {})
                for class_name, count in class_dist.items():
                    details += f"  - {class_name}: {count}\n"
                details += "\n详细结果:\n"
                results = record.get('results', [])
                if results:
                    for i, result in enumerate(results):
                        if isinstance(result, dict) and 'frame' in result:
                            details += f"  帧 {result['frame']}:\n"
                            for detection in result.get('results', []):
                                try:
                                    conf = float(detection.get('confidence', 0))
                                    details += f"    - {detection.get('class', 'unknown')} (置信度: {conf:.2f})\n"
                                except:
                                    details += f"    - {detection.get('class', 'unknown')} (置信度: N/A)\n"
                        elif isinstance(result, list):
                            for detection in result:
                                try:
                                    conf = float(detection.get('confidence', 0))
                                    details += f"  - {detection.get('class', 'unknown')} (置信度: {conf:.2f})\n"
                                except:
                                    details += f"  - {detection.get('class', 'unknown')} (置信度: N/A)\n"
                else:
                    details += "  无详细结果"
                self.detail_text.setText(details)
        except Exception as e:
            self.detail_text.setText(f"显示详情时出错: {str(e)}")
    
    def export_csv(self):
        """导出CSV"""
        if not self.history_data:
            self.status_label.setText("没有历史记录可导出")
            return
        
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getSaveFileName(self, "保存CSV", "", "CSV Files (*.csv)")
        if file_path:
            try:
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["记录 ID", "检测时间", "类型", "文件/来源", "模型", "目标总数", "类别分布"])
                    for record in self.history_data:
                        class_dist = record.get("class_distribution", {})
                        dist_text = ", ".join([f"{k}:{v}" for k, v in class_dist.items()])
                        writer.writerow([
                            record.get("id", "-"),
                            record.get("timestamp", "-"),
                            record.get("type", "-"),
                            record.get("source", "-"),
                            record.get("model", "-"),
                            record.get("target_count", 0),
                            dist_text
                        ])
                    self.status_label.setText(f"CSV已导出: {file_path}")
            except Exception as e:
                self.status_label.setText(f"导出失败: {str(e)}")
    
    def clear_history(self):
        """清空历史"""
        history_file = os.path.join("logs", "detection_history.json")
        if os.path.exists(history_file):
            try:
                os.remove(history_file)
                self.history_data = []
                self.update_table()
                self.detail_text.clear()
                self.status_label.setText("历史记录已清空")
            except Exception as e:
                self.status_label.setText(f"清空失败: {str(e)}")
        else:
            self.status_label.setText("暂无历史记录")
