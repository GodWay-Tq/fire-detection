# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog, QSlider, QGroupBox, QGridLayout
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QPixmap, QImage
    print("Video detection using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog, QSlider, QGroupBox, QGridLayout
        from PyQt5.QtCore import Qt, QTimer
        from PyQt5.QtGui import QPixmap, QImage
        print("Video detection using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        import sys
        sys.exit(1)
import cv2
import numpy as np
import os
from datetime import datetime

class VideoDetectionTab(QWidget):
    def __init__(self):
        super().__init__()
        self.video_path = None
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.process_frame)
        self.is_detecting = False
        self.frame_interval = 1  # 检测间隔，默认为1帧
        self.frame_count = 0
        self.detection_results = []
        
        # FPS 计算
        self.last_frame_time = 0
        self.current_fps = 0
        self.fps_update_counter = 0
        import time
        self.time_module = time
        
        # 显示优化
        self.display_skip = 0  # 跳帧显示，0=每帧都显示
        self.last_displayed_frame = None  # 缓存上一帧用于跳帧显示
        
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
            QSlider {
                background-color: #16213e;
                color: #4cc9f0;
            }
            QSlider::handle {
                background-color: #4cc9f0;
                border-radius: 5px;
            }
        """)
        
        # 创建布局
        main_layout = QVBoxLayout()
        
        # 按钮布局
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)  # 按钮间距
        
        # 打开视频按钮
        self.open_button = QPushButton("打开视频")
        self.open_button.setMinimumWidth(120)
        self.open_button.setMinimumHeight(40)
        self.open_button.setMaximumWidth(200)
        self.open_button.clicked.connect(self.open_video)
        button_layout.addWidget(self.open_button)
        
        # 开始检测按钮
        self.detect_button = QPushButton("开始检测")
        self.detect_button.setMinimumWidth(120)
        self.detect_button.setMinimumHeight(40)
        self.detect_button.setMaximumWidth(200)
        self.detect_button.clicked.connect(self.start_detection)
        button_layout.addWidget(self.detect_button)
        
        # 停止检测按钮
        self.stop_button = QPushButton("停止检测")
        self.stop_button.setMinimumWidth(120)
        self.stop_button.setMinimumHeight(40)
        self.stop_button.setMaximumWidth(200)
        self.stop_button.clicked.connect(self.stop_detection)
        self.stop_button.setEnabled(False)
        button_layout.addWidget(self.stop_button)
        
        # 导出结果按钮
        self.export_button = QPushButton("导出结果")
        self.export_button.setMinimumWidth(120)
        self.export_button.setMinimumHeight(40)
        self.export_button.setMaximumWidth(200)
        self.export_button.clicked.connect(self.export_results)
        button_layout.addWidget(self.export_button)
        
        # 清除按钮
        self.clear_button = QPushButton("清除")
        self.clear_button.setMinimumWidth(120)
        self.clear_button.setMinimumHeight(40)
        self.clear_button.setMaximumWidth(200)
        self.clear_button.clicked.connect(self.clear)
        button_layout.addWidget(self.clear_button)
        
        # 左侧添加弹性空间
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        
        # 视频预览和结果布局
        preview_layout = QHBoxLayout()
        preview_layout.setStretch(0, 3)  # 左侧视频预览占 3 份
        
        # 视频预览
        self.video_preview = QLabel()
        self.video_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_preview.setStyleSheet("border: 1px solid #0f3460; border-radius: 5px;")
        self.video_preview.setMinimumWidth(400)  # 设置最小宽度
        preview_layout.addWidget(self.video_preview)
        
        # 检测结果
        result_widget = QWidget()
        result_widget.setMaximumWidth(400)  # 限制右侧面板最大宽度
        result_widget.setMinimumWidth(320)  # 设置最小宽度
        result_layout = QVBoxLayout()
        result_layout.setSpacing(10)
        
        # 检测设置
        settings_group = QGroupBox("检测设置")
        settings_layout = QGridLayout()
        
        self.interval_label = QLabel(f"检测间隔: {self.frame_interval} 帧")
        self.interval_slider = QSlider(Qt.Orientation.Horizontal)
        self.interval_slider.setMinimum(1)
        self.interval_slider.setMaximum(10)
        self.interval_slider.setValue(self.frame_interval)
        self.interval_slider.valueChanged.connect(self.update_interval)
        
        # 跳帧显示设置（显示用，不影响检测）
        self.display_skip_label = QLabel("显示跳帧: 0")
        self.display_skip_slider = QSlider(Qt.Orientation.Horizontal)
        self.display_skip_slider.setMinimum(0)
        self.display_skip_slider.setMaximum(5)
        self.display_skip_slider.setValue(0)
        self.display_skip_slider.valueChanged.connect(self.update_display_skip)
        self.display_skip = 0  # 默认每帧都显示
        
        settings_layout.addWidget(self.interval_label, 0, 0)
        settings_layout.addWidget(self.interval_slider, 0, 1)
        settings_layout.addWidget(self.display_skip_label, 1, 0)
        settings_layout.addWidget(self.display_skip_slider, 1, 1)
        
        settings_group.setLayout(settings_layout)
        result_layout.addWidget(settings_group)
        
        # 统计信息
        stats_group = QGroupBox("统计信息")
        stats_layout = QGridLayout()
        
        self.frame_count_label = QLabel("当前帧: 0")
        self.target_count_label = QLabel("目标数: 0")
        self.fps_label = QLabel("FPS: 0")
        
        stats_layout.addWidget(self.frame_count_label, 0, 0)
        stats_layout.addWidget(self.target_count_label, 0, 1)
        stats_layout.addWidget(self.fps_label, 1, 0)
        
        stats_group.setLayout(stats_layout)
        result_layout.addWidget(stats_group)
        
        # 类别分布
        class_group = QGroupBox("类别分布")
        self.class_distribution_label = QLabel("无数据")
        class_group.setLayout(QVBoxLayout())
        class_group.layout().addWidget(self.class_distribution_label)
        result_layout.addWidget(class_group)
        
        result_widget.setLayout(result_layout)
        preview_layout.addWidget(result_widget)
        
        main_layout.addLayout(preview_layout)
        
        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #4cc9f0;")
        main_layout.addWidget(self.status_label)
        
        self.setLayout(main_layout)
    
    def open_video(self):
        """打开视频"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(self, "选择视频", "", "Video Files (*.mp4 *.avi *.mov)")
        if file_path:
            self.video_path = file_path
            self.status_label.setText(f"文件: {os.path.basename(self.video_path)}")
    
    def start_detection(self):
        """开始检测"""
        if not self.video_path:
            self.status_label.setText("请先打开视频")
            return
        
        try:
            # 尝试导入必要的库
            try:
                from ultralytics import YOLO
                import cv2
                import numpy as np
            except ImportError as e:
                self.status_label.setText(f"缺少必要的库: {str(e)}。请安装: pip install ultralytics opencv-python numpy")
                return
            
            # 打开视频
            self.cap = cv2.VideoCapture(self.video_path)
            if not self.cap.isOpened():
                raise Exception("无法打开视频")
            
            # 初始化变量
            self.is_detecting = True
            self.frame_count = 0
            self.detection_results = []
            self.last_frame_time = 0
            self.current_fps = 0
            self.last_displayed_frame = None
            
            # 加载模型
            model_path = "models/best.pt"
            if os.path.exists(model_path):
                self.model = YOLO(model_path)
            else:
                self.model = YOLO("yolov8n.pt")
            
            # 开始定时器
            self.timer.start(33)  # 约30fps
            
            # 更新按钮状态
            self.detect_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.status_label.setText("正在检测...")
            
        except Exception as e:
            self.status_label.setText(f"检测失败: {str(e)}")
    
    def stop_detection(self):
        """停止检测"""
        try:
            self.is_detecting = False
            self.timer.stop()
            if self.cap:
                self.cap.release()
                self.cap = None
            
            # 保存历史记录
            if self.detection_results:
                self.save_history()
            
            self.detect_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.status_label.setText("检测已停止")
        except Exception as e:
            print(f"停止检测时出错: {e}")
            self.detect_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.status_label.setText(f"检测已停止（保存历史失败）")
    
    def process_frame(self):
        """处理每一帧"""
        if not self.is_detecting or not self.cap:
            return
        
        try:
            # 计算 FPS
            current_time = self.time_module.time()
            if self.last_frame_time > 0:
                elapsed = current_time - self.last_frame_time
                if elapsed > 0:
                    self.current_fps = 1.0 / elapsed
            self.last_frame_time = current_time
            
            ret, frame = self.cap.read()
            if not ret:
                self.stop_detection()
                self.status_label.setText("视频处理完成")
                return
            
            self.frame_count += 1
            
            # 跳帧显示优化
            should_update_display = True
            if self.display_skip > 0 and self.frame_count % (self.display_skip + 1) != 0:
                # 跳过这帧的显示，直接使用上一帧
                should_update_display = False
                if self.last_displayed_frame is not None:
                    self.update_preview(self.last_displayed_frame, from_cache=True)
                    self.update_stats()
                return
            
            # 按间隔检测
            if self.frame_count % self.frame_interval == 0:
                # 检测
                results = self.model(frame)
                
                # 处理结果
                frame_results = []
                for result in results:
                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        confidence = float(box.conf[0])
                        x1, y1, x2, y2 = box.xyxy[0].tolist()
                        class_name = result.names[class_id]
                        frame_results.append({
                            "class": class_name,
                            "confidence": confidence,
                            "bbox": [x1, y1, x2, y2]
                        })
                
                # 绘制检测结果
                for result in frame_results:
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
                    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                    
                    # 绘制标签
                    label = f"{class_name} {confidence:.2f}"
                    cv2.putText(frame, label, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
                
                # 保存结果
                self.detection_results.append({
                "frame": self.frame_count,
                "results": frame_results
            })
        
        # 缓存当前帧用于跳帧显示
            self.last_displayed_frame = frame.copy()
            
            # 更新预览
            self.update_preview(frame, from_cache=False)
            
            # 更新统计信息
            self.update_stats()
        except Exception as e:
            print(f"处理帧时出错: {e}")
    
    def update_preview(self, frame, from_cache=False):
        """更新预览"""
        if frame is not None:
            # 转换OpenCV图像为QPixmap
            height, width, channel = frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format.Format_BGR888)
            pixmap = QPixmap.fromImage(q_image)
            
            # 调整大小
            max_width = 600
            max_height = 400
            if pixmap.width() > max_width or pixmap.height() > max_height:
                pixmap = pixmap.scaled(max_width, max_height, Qt.AspectRatioMode.KeepAspectRatio)
            
            self.video_preview.setPixmap(pixmap)
    
    def update_stats(self):
        """更新统计信息"""
        # 更新当前帧
        self.frame_count_label.setText(f"当前帧: {self.frame_count}")
        
        # 更新 FPS
        self.fps_label.setText(f"FPS: {self.current_fps:.1f}")
        
        # 统计目标数
        total_targets = sum(len(r["results"]) for r in self.detection_results)
        self.target_count_label.setText(f"目标数: {total_targets}")
        
        # 统计类别分布
        class_distribution = {}
        for frame_result in self.detection_results:
            for result in frame_result["results"]:
                class_name = result["class"]
                class_distribution[class_name] = class_distribution.get(class_name, 0) + 1
        
        # 更新类别分布标签
        distribution_text = "\n".join([f"{k}: {v}" for k, v in class_distribution.items()])
        self.class_distribution_label.setText(distribution_text if distribution_text else "无数据")
    
    def update_interval(self, value):
        """更新检测间隔"""
        self.frame_interval = value
        self.interval_label.setText(f"检测间隔: {self.frame_interval} 帧")
    
    def update_display_skip(self, value):
        """更新显示跳帧数"""
        self.display_skip = value
        self.display_skip_label.setText(f"显示跳帧: {value}")
    
    def export_results(self):
        """导出结果"""
        if not self.detection_results:
            self.status_label.setText("没有检测结果可导出")
            return
        
        # 保存检测历史
        self.save_history()
        self.status_label.setText("结果已导出到历史记录")
    
    def clear(self):
        """清除"""
        self.stop_detection()
        self.video_path = None
        self.video_preview.clear()
        self.status_label.setText("就绪")
        self.frame_count_label.setText("当前帧: 0")
        self.target_count_label.setText("目标数: 0")
        self.class_distribution_label.setText("无数据")
        self.fps_label.setText("FPS: 0")
        self.last_frame_time = 0
        self.current_fps = 0
        self.last_displayed_frame = None
        self.display_skip = 0
        self.display_skip_label.setText("显示跳帧: 0")
        self.display_skip_slider.setValue(0)
    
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
            total_targets = 0
            for frame_result in self.detection_results:
                for result in frame_result["results"]:
                    class_name = result["class"]
                    class_distribution[class_name] = class_distribution.get(class_name, 0) + 1
                    total_targets += 1
            
            # 创建历史记录
            record = {
                "id": len(history) + 1,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": "视频",
                "source": os.path.basename(self.video_path) if self.video_path else "unknown",
                "model": "best.pt",
                "target_count": total_targets,
                "class_distribution": class_distribution,
                "results": self.detection_results
            }
            
            # 添加到历史记录
            history.append(record)
            
            # 使用原子写入保存（确保不会损坏文件）
            success = atomic_json_write(history_file, history)
            if success:
                print(f"[SUCCESS] 成功保存视频检测历史记录 (ID: {record['id']})")
            else:
                print(f"[ERROR] 保存视频检测历史记录失败")
                
        except Exception as e:
            print(f"[ERROR] save_history 异常: {e}")
            raise
