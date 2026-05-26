# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
        QFileDialog, QGroupBox, QGridLayout, QTableWidget, QHeaderView, QTableWidgetItem
    )
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QPixmap, QImage
    print("Image detection using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import (
            QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
            QFileDialog, QGroupBox, QGridLayout, QTableWidget, QHeaderView, QTableWidgetItem
        )
        from PyQt5.QtCore import Qt
        from PyQt5.QtGui import QPixmap, QImage
        print("Image detection using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        import sys
        sys.exit(1)

import cv2
import numpy as np
import os
from datetime import datetime
import csv

class ImageDetectionTab(QWidget):
    def __init__(self):
        super().__init__()
        self.image_path = None
        self.detection_results = []
        self.model = None
        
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
                padding: 8px 15px;
                font-size: 14px;
                min-width: 120px;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #16213e;
            }
            QPushButton:pressed {
                background-color: #0a2647;
            }
            QGroupBox {
                border: 1px solid #0f3460;
                border-radius: 5px;
                margin-top: 15px;
                padding: 10px;
                padding-top: 25px;
                color: #ffffff;
                font-size: 14px;
                font-weight: bold;
            }
            QGroupBox::title {
                color: #ffffff;
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 10px;
                top: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QTableWidget {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #0f3460;
                color: #ffffff;
                padding: 5px;
                border: none;
                font-weight: bold;
            }
        """)
        
        # 主布局
        main_layout = QVBoxLayout()
        
        # 按钮布局
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # 打开图片按钮
        self.open_button = QPushButton("打开图片")
        self.open_button.setMinimumWidth(120)
        self.open_button.setMinimumHeight(40)
        self.open_button.setMaximumWidth(200)
        self.open_button.clicked.connect(self.open_image)
        button_layout.addWidget(self.open_button)
        
        # 开始检测按钮
        self.detect_button = QPushButton("开始检测")
        self.detect_button.setMinimumWidth(120)
        self.detect_button.setMinimumHeight(40)
        self.detect_button.setMaximumWidth(200)
        self.detect_button.clicked.connect(self.detect_image)
        button_layout.addWidget(self.detect_button)
        
        # 导出图片按钮
        self.export_image_button = QPushButton("导出图片")
        self.export_image_button.setMinimumWidth(120)
        self.export_image_button.setMinimumHeight(40)
        self.export_image_button.setMaximumWidth(200)
        self.export_image_button.clicked.connect(self.export_image)
        button_layout.addWidget(self.export_image_button)
        
        # 导出 CSV 按钮
        self.export_csv_button = QPushButton("导出 CSV")
        self.export_csv_button.setMinimumWidth(120)
        self.export_csv_button.setMinimumHeight(40)
        self.export_csv_button.setMaximumWidth(200)
        self.export_csv_button.clicked.connect(self.export_csv)
        button_layout.addWidget(self.export_csv_button)
        
        # 清除按钮
        self.clear_button = QPushButton("清除")
        self.clear_button.setMinimumWidth(120)
        self.clear_button.setMinimumHeight(40)
        self.clear_button.setMaximumWidth(200)
        self.clear_button.clicked.connect(self.clear)
        button_layout.addWidget(self.clear_button)
        
        # 左侧添加弹性空间，使按钮居中
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        
        # 图片预览和结果布局
        preview_layout = QHBoxLayout()
        preview_layout.setStretch(0, 2)  # 图片区域占 2 份
        preview_layout.setStretch(1, 1)  # 结果区域占 1 份
        
        # 图片预览
        self.image_preview = QLabel()
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setStyleSheet("border: 1px solid #0f3460; border-radius: 5px;")
        self.image_preview.setMinimumWidth(500)
        preview_layout.addWidget(self.image_preview)
        
        # 识别结果
        result_widget = QWidget()
        result_widget.setMinimumWidth(450)  # 增宽结果区域
        result_widget.setMaximumWidth(600)
        result_layout = QVBoxLayout()
        result_layout.setSpacing(15)  # 增大间距
        
        # 统计摘要
        stats_group = QGroupBox("统计摘要")
        stats_layout = QGridLayout()
        stats_layout.setSpacing(10)  # 增大统计信息间距
        stats_layout.setContentsMargins(10, 15, 10, 15)
        
        self.target_count_label = QLabel("目标数：0")
        self.class_count_label = QLabel("类别数：0")
        self.avg_confidence_label = QLabel("平均置信度：0%")
        self.max_confidence_label = QLabel("最高置信度：0%")
        
        # 设置字体大小，使其更醒目
        for label in [self.target_count_label, self.class_count_label, 
                     self.avg_confidence_label, self.max_confidence_label]:
            label.setStyleSheet("font-size: 15px; font-weight: bold;")
        
        stats_layout.addWidget(self.target_count_label, 0, 0)
        stats_layout.addWidget(self.class_count_label, 0, 1)
        stats_layout.addWidget(self.avg_confidence_label, 1, 0)
        stats_layout.addWidget(self.max_confidence_label, 1, 1)
        
        # 添加弹性空间，使标签分布均匀
        stats_layout.setColumnStretch(0, 1)
        stats_layout.setColumnStretch(1, 1)
        
        stats_group.setLayout(stats_layout)
        result_layout.addWidget(stats_group)
        
        # 详细数据
        detail_group = QGroupBox("详细数据")
        self.detail_table = QTableWidget()
        self.detail_table.setColumnCount(4)
        self.detail_table.setHorizontalHeaderLabels(["类别", "数量", "占比", "平均置信度"])
        
        # 设置表格样式
        self.detail_table.verticalHeader().setVisible(False)  # 隐藏行标题
        self.detail_table.setAlternatingRowColors(True)  # 交替行颜色
        self.detail_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.detail_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)  # 不可编辑
        
        # 使用自动列宽调整
        header = self.detail_table.horizontalHeader()
        for i in range(4):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        # 设置最小宽度
        self.detail_table.setMinimumWidth(420)
        
        # 设置行高
        self.detail_table.verticalHeader().setDefaultSectionSize(40)
        
        self.detail_table.setMinimumHeight(180)
        self.detail_table.setMaximumHeight(250)
        
        detail_group.setLayout(QVBoxLayout())
        detail_group.layout().addWidget(self.detail_table)
        result_layout.addWidget(detail_group)
        
        # 置信度分布
        confidence_group = QGroupBox("置信度分布")
        self.confidence_label = QLabel("无数据")
        self.confidence_label.setWordWrap(True)
        self.confidence_label.setStyleSheet("font-size: 13px; padding: 10px;")
        self.confidence_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        confidence_group.setLayout(QVBoxLayout())
        confidence_group.layout().addWidget(self.confidence_label)
        result_layout.addWidget(confidence_group)
        
        result_widget.setLayout(result_layout)
        preview_layout.addWidget(result_widget)
        
        main_layout.addLayout(preview_layout)
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #4cc9f0;")
        main_layout.addWidget(self.status_label)
        
        self.setLayout(main_layout)
    
    def open_image(self):
        """打开图片"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(self, "选择图片", "", "Image Files (*.png *.jpg *.jpeg)")
        if file_path:
            self.image_path = file_path
            self.load_image()
    
    def load_image(self):
        """加载图片"""
        if self.image_path:
            pixmap = QPixmap(self.image_path)
            scaled_pixmap = pixmap.scaled(
                self.image_preview.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_preview.setPixmap(scaled_pixmap)
            self.status_label.setText(f"已加载：{os.path.basename(self.image_path)}")
            
            # 强制刷新布局
            self.layout().update()
            self.updateGeometry()
    
    def detect_image(self):
        """检测图片"""
        if not self.image_path:
            self.status_label.setText("请先选择图片")
            return
        
        # 加载模型
        if self.model is None:
            try:
                from ultralytics import YOLO
                model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "best.pt")
                if not os.path.exists(model_path):
                    model_path = "yolov8n.pt"
                self.model = YOLO(model_path)
                self.status_label.setText(f"模型加载成功：{os.path.basename(model_path)}")
            except Exception as e:
                self.status_label.setText(f"模型加载失败：{str(e)}")
                return
        
        # 检测
        try:
            results = self.model(self.image_path)
            self.process_results(results)
            self.save_history()  # 保存历史记录
            self.status_label.setText("检测完成")
        except Exception as e:
            self.status_label.setText(f"检测失败：{str(e)}")
    
    def process_results(self, results):
        """处理检测结果"""
        self.detection_results = []
        
        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                class_name = result.names[class_id]
                
                self.detection_results.append({
                    "class": class_name,
                    "confidence": confidence,
                    "bbox": [x1, y1, x2, y2]
                })
        
        # 绘制结果
        self.draw_results()
        
        # 更新统计信息
        self.update_stats()
    
    def draw_results(self):
        """绘制检测结果"""
        if not self.image_path or not self.detection_results:
            return
        
        # 读取图片
        image = cv2.imread(self.image_path)
        if image is None:
            return
        
        # 绘制每个检测结果
        for result in self.detection_results:
            x1, y1, x2, y2 = result["bbox"]
            class_name = result["class"]
            confidence = result["confidence"]
            
            # 不同类别使用不同颜色
            if class_name == 'Fire':
                color = (0, 0, 255)  # 红色 - 火焰
            elif class_name == 'Smoke':
                color = (0, 0, 0)  # 黑色 - 烟雾
            else:
                color = (0, 255, 0)
            
            # 绘制边界框
            cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
            
            # 绘制标签
            label = f"{class_name} {confidence:.2f}"
            cv2.putText(image, label, (int(x1), int(y1) - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        
        # 转换为 RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # 转换为 QPixmap
        h, w, ch = image_rgb.shape
        bytes_per_line = ch * w
        qimage = QImage(image_rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)
        
        # 缩放并显示
        scaled_pixmap = pixmap.scaled(
            self.image_preview.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.image_preview.setPixmap(scaled_pixmap)
    
    def update_stats(self):
        """更新统计信息"""
        if not self.detection_results:
            self.target_count_label.setText("目标数：0")
            self.class_count_label.setText("类别数：0")
            self.avg_confidence_label.setText("平均置信度：0%")
            self.max_confidence_label.setText("最高置信度：0%")
            
            # 清空表格并显示提示
            self.detail_table.setRowCount(0)
            self.detail_table.setRowCount(1)
            self.detail_table.setItem(0, 0, QTableWidgetItem("暂无检测数据"))
            self.detail_table.setSpan(0, 0, 1, 4)  # 合并 4 列
            
            self.confidence_label.setText("无数据")
            return
        
        # 目标数
        target_count = len(self.detection_results)
        self.target_count_label.setText(f"目标数：{target_count}")
        
        # 类别数
        classes = set(r["class"] for r in self.detection_results)
        self.class_count_label.setText(f"类别数：{len(classes)}")
        
        # 平均置信度
        avg_conf = sum(r["confidence"] for r in self.detection_results) / target_count
        self.avg_confidence_label.setText(f"平均置信度：{avg_conf:.1%}")
        
        # 最高置信度
        max_conf = max(r["confidence"] for r in self.detection_results)
        self.max_confidence_label.setText(f"最高置信度：{max_conf:.1%}")
        
        # 详细数据
        class_stats = {}
        for result in self.detection_results:
            class_name = result["class"]
            if class_name not in class_stats:
                class_stats[class_name] = {"count": 0, "total_conf": 0}
            class_stats[class_name]["count"] += 1
            class_stats[class_name]["total_conf"] += result["confidence"]
        
        # 设置表格行数
        self.detail_table.setRowCount(len(class_stats))
        
        # 填充表格数据
        for row, (class_name, stats) in enumerate(class_stats.items()):
            count = stats["count"]
            ratio = count / target_count
            avg_conf = stats["total_conf"] / count
            
            # 类别
            class_item = QTableWidgetItem(class_name)
            class_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.detail_table.setItem(row, 0, class_item)
            
            # 数量
            count_item = QTableWidgetItem(str(count))
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.detail_table.setItem(row, 1, count_item)
            
            # 占比
            ratio_item = QTableWidgetItem(f"{ratio:.1%}")
            ratio_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.detail_table.setItem(row, 2, ratio_item)
            
            # 平均置信度
            conf_item = QTableWidgetItem(f"{avg_conf:.1%}")
            conf_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.detail_table.setItem(row, 3, conf_item)
        
        # 置信度分布
        conf_text = ""
        for class_name, stats in class_stats.items():
            avg_conf = stats["total_conf"] / stats["count"]
            conf_text += f"{class_name}: {avg_conf:.1%} ({stats['count']}个)\n"
        self.confidence_label.setText(conf_text)
    
    def export_image(self):
        """导出图片"""
        if not self.detection_results:
            self.status_label.setText("没有检测结果可导出")
            return
        
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getSaveFileName(self, "保存图片", "", "Image Files (*.png *.jpg *.jpeg)")
        if file_path:
            # 重新绘制并保存
            image = cv2.imread(self.image_path)
            if image is None:
                return
            
            for result in self.detection_results:
                x1, y1, x2, y2 = result["bbox"]
                class_name = result["class"]
                confidence = result["confidence"]
                
                if class_name == 'Fire':
                    color = (0, 0, 255)
                elif class_name == 'Smoke':
                    color = (0, 0, 0)
                else:
                    color = (0, 255, 0)
                
                cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                label = f"{class_name} {confidence:.2f}"
                cv2.putText(image, label, (int(x1), int(y1) - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            
            cv2.imwrite(file_path, image)
            self.status_label.setText(f"图片已保存：{os.path.basename(file_path)}")
    
    def export_csv(self):
        """导出 CSV"""
        if not self.detection_results:
            self.status_label.setText("没有检测结果可导出")
            return
        
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getSaveFileName(self, "保存 CSV", "", "CSV Files (*.csv)")
        if file_path:
            with open(file_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["类别", "置信度", "x1", "y1", "x2", "y2"])
                for result in self.detection_results:
                    x1, y1, x2, y2 = result["bbox"]
                    writer.writerow([result["class"], result["confidence"], x1, y1, x2, y2])
            self.status_label.setText(f"CSV 已保存：{os.path.basename(file_path)}")
    
    def clear(self):
        """清除"""
        self.image_path = None
        self.detection_results = []
        self.image_preview.clear()
        self.status_label.setText("就绪")
        self.target_count_label.setText("目标数：0")
        self.class_count_label.setText("类别数：0")
        self.avg_confidence_label.setText("平均置信度：0%")
        self.max_confidence_label.setText("最高置信度：0%")
        self.detail_table.setRowCount(0)
        self.confidence_label.setText("无数据")
    
    def save_history(self):
        """保存检测历史（使用原子写入，确保数据安全）"""
        if not self.detection_results:
            return
        
        try:
            from ui.safe_file_utils import safe_json_read, atomic_json_write
            
            # 确保历史记录目录存在
            history_dir = "logs"
            if not os.path.exists(history_dir):
                os.makedirs(history_dir)
            
            history_file = os.path.join(history_dir, "detection_history.json")
            
            # 安全读取现有历史记录
            history, read_success, _ = safe_json_read(history_file)
            if not read_success and os.path.exists(history_file):
                print(f"[WARNING] 读取现有历史记录失败，将创建新文件")
                history = []
            
            # 统计类别分布
            class_distribution = {}
            for result in self.detection_results:
                class_name = result["class"]
                class_distribution[class_name] = class_distribution.get(class_name, 0) + 1
            
            # 创建历史记录
            record = {
                "id": len(history) + 1,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": "图片",
                "source": os.path.basename(self.image_path) if self.image_path else "unknown",
                "model": "best.pt",
                "target_count": len(self.detection_results),
                "class_distribution": class_distribution,
                "results": self.detection_results
            }
            
            # 添加到历史记录
            history.append(record)
            
            # 使用原子写入保存（确保不会损坏文件）
            success = atomic_json_write(history_file, history)
            if success:
                print(f"[SUCCESS] 成功保存图片检测历史记录 (ID: {record['id']})")
            else:
                print(f"[ERROR] 保存图片检测历史记录失败")
                
        except Exception as e:
            print(f"[ERROR] save_history 异常: {e}")
