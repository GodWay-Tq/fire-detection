# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QFileDialog, QGroupBox, QGridLayout, QDoubleSpinBox, QSpinBox
    from PyQt6.QtCore import Qt
    print("Model management using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, QFileDialog, QGroupBox, QGridLayout, QDoubleSpinBox, QSpinBox
        from PyQt5.QtCore import Qt
        print("Model management using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        import sys
        sys.exit(1)
import os
import json

class ModelManagementTab(QWidget):
    def __init__(self):
        super().__init__()
        self.current_model = None
        self.model_config = {
            "confidence": 0.25,
            "iou": 0.45,
            "max_det": 300
        }
        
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
            QLineEdit {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 6px;
            }
            QDoubleSpinBox, QSpinBox {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 6px;
            }
            QDoubleSpinBox::up-button, QSpinBox::up-button {
                background-color: #0f3460;
            }
            QDoubleSpinBox::down-button, QSpinBox::down-button {
                background-color: #0f3460;
            }
        """)
        
        # 创建布局
        main_layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("模型管理")
        title_label.setFont(self.font())
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        main_layout.addWidget(title_label)
        
        # 当前状态
        self.status_label = QLabel("当前状态：未加载模型")
        self.status_label.setStyleSheet("color: #f1faee;")
        main_layout.addWidget(self.status_label)
        
        # 模型文件设置
        model_group = QGroupBox("模型文件设置")
        model_layout = QGridLayout()
        
        model_path_label = QLabel("模型路径:")
        model_layout.addWidget(model_path_label, 0, 0)
        
        self.model_path_input = QLineEdit()
        model_layout.addWidget(self.model_path_input, 0, 1)
        
        browse_button = QPushButton("浏览")
        browse_button.clicked.connect(self.browse_model)
        model_layout.addWidget(browse_button, 0, 2)
        
        # 模型文件存在检查
        self.model_exists_label = QLabel("")
        model_layout.addWidget(self.model_exists_label, 1, 1)
        
        # 验证并加载模型按钮
        load_button = QPushButton("验证并加载模型")
        load_button.clicked.connect(self.load_model)
        model_layout.addWidget(load_button, 2, 1)
        
        # 默认模型信息
        default_model_label = QLabel("默认模型：models/best.pt")
        model_layout.addWidget(default_model_label, 3, 1)
        
        model_group.setLayout(model_layout)
        main_layout.addWidget(model_group)
        
        # 检测参数设置
        params_group = QGroupBox("检测参数设置")
        params_layout = QGridLayout()
        
        # 置信度阈值
        confidence_label = QLabel("置信度阈值:")
        params_layout.addWidget(confidence_label, 0, 0)
        
        self.confidence_spin = QDoubleSpinBox()
        self.confidence_spin.setRange(0.01, 1.0)
        self.confidence_spin.setSingleStep(0.01)
        self.confidence_spin.setValue(self.model_config["confidence"])
        params_layout.addWidget(self.confidence_spin, 0, 1)
        
        confidence_hint = QLabel("(0.01 - 1.0, 越高过滤越严格)")
        params_layout.addWidget(confidence_hint, 0, 2)
        
        # IoU 阈值
        iou_label = QLabel("IoU 阈值:")
        params_layout.addWidget(iou_label, 1, 0)
        
        self.iou_spin = QDoubleSpinBox()
        self.iou_spin.setRange(0.01, 1.0)
        self.iou_spin.setSingleStep(0.01)
        self.iou_spin.setValue(self.model_config["iou"])
        params_layout.addWidget(self.iou_spin, 1, 1)
        
        iou_hint = QLabel("(NMS 重叠阈值，越高去重越严格)")
        params_layout.addWidget(iou_hint, 1, 2)
        
        # 最大检测数
        max_det_label = QLabel("最大检测数:")
        params_layout.addWidget(max_det_label, 2, 0)
        
        self.max_det_spin = QSpinBox()
        self.max_det_spin.setRange(1, 1000)
        self.max_det_spin.setValue(self.model_config["max_det"])
        params_layout.addWidget(self.max_det_spin, 2, 1)
        
        max_det_hint = QLabel("(每帧最多保留多少个检测框)")
        params_layout.addWidget(max_det_hint, 2, 2)
        
        # 保存设置按钮
        save_button = QPushButton("保存设置")
        save_button.clicked.connect(self.save_settings)
        params_layout.addWidget(save_button, 3, 1)
        
        params_group.setLayout(params_layout)
        main_layout.addWidget(params_group)
        
        # 模型信息 & 类别说明
        info_group = QGroupBox("模型信息 & 类别说明")
        info_layout = QVBoxLayout()
        
        self.model_info_label = QLabel("加载模型后将在此显示模型信息")
        info_layout.addWidget(self.model_info_label)
        
        info_group.setLayout(info_layout)
        main_layout.addWidget(info_group)
        
        self.setLayout(main_layout)
        
        # 加载配置
        self.load_config()
    
    def browse_model(self):
        """浏览模型文件"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(self, "选择模型文件", "", "Model Files (*.pt)")
        if file_path:
            self.model_path_input.setText(file_path)
            self.check_model_exists()
    
    def check_model_exists(self):
        """检查模型文件是否存在"""
        model_path = self.model_path_input.text()
        if os.path.exists(model_path):
            file_size = os.path.getsize(model_path) / (1024 * 1024)  # 转换为 MB
            self.model_exists_label.setText(f"<font color='#4cc9f0'>模型文件存在 ({file_size:.1f} MB)</font>")
        else:
            self.model_exists_label.setText("<font color='#e63946'>模型文件不存在</font>")
    
    def load_model(self):
        """加载模型"""
        model_path = self.model_path_input.text()
        if not os.path.exists(model_path):
            self.status_label.setText("模型文件不存在")
            return
        
        try:
            # 尝试导入必要的库
            try:
                from ultralytics import YOLO
            except ImportError as e:
                self.status_label.setText(f"缺少必要的库：{str(e)}。请安装：pip install ultralytics")
                return
            
            model = YOLO(model_path)
            self.current_model = model
            
            # 获取模型信息
            model_info = f"模型：{os.path.basename(model_path)}\n"
            model_info += f"类别数：{len(model.names)}\n"
            model_info += f"类别：{', '.join(model.names.values())}\n"
            model_info += f"任务类型：{model.task}\n"
            
            self.model_info_label.setText(model_info)
            self.status_label.setText(f"当前状态：已加载模型 - {os.path.basename(model_path)}")
            
        except Exception as e:
            self.status_label.setText(f"加载模型失败：{str(e)}")
    
    def save_settings(self):
        """保存设置"""
        self.model_config["confidence"] = self.confidence_spin.value()
        self.model_config["iou"] = self.iou_spin.value()
        self.model_config["max_det"] = self.max_det_spin.value()
        
        # 保存配置到文件
        config_file = os.path.join("config", "model_config.json")
        if not os.path.exists("config"):
            os.makedirs("config")
        
        with open(config_file, 'w') as f:
            json.dump(self.model_config, f, indent=2)
        
        self.status_label.setText("设置已保存")
    
    def load_config(self):
        """加载配置"""
        config_file = os.path.join("config", "model_config.json")
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    self.model_config.update(config)
                    self.confidence_spin.setValue(self.model_config["confidence"])
                    self.iou_spin.setValue(self.model_config["iou"])
                    self.max_det_spin.setValue(self.model_config["max_det"])
            except Exception as e:
                pass
        else:
            # 确保 config 目录存在
            if not os.path.exists("config"):
                os.makedirs("config")
            # 保存默认配置
            with open(config_file, 'w') as f:
                json.dump(self.model_config, f, indent=2)
