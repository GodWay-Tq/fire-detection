# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QPushButton
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont
    print("Main window using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QLabel, QPushButton
        from PyQt5.QtCore import Qt
        from PyQt5.QtGui import QFont
        print("Main window using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        import sys
        sys.exit(1)

# 导入子模块
try:
    # 尝试导入所有子模块
    try:
        from ui.image_detection import ImageDetectionTab
        from ui.video_detection import VideoDetectionTab
        from ui.camera_detection import CameraDetectionTab
        from ui.detection_history import DetectionHistoryTab
        from ui.model_management import ModelManagementTab
        from ui.metrics_display import MetricsDisplayTab
    except ImportError:
        # 如果导入失败，尝试直接从当前目录导入
        import sys
        sys.path.append('ui')
        from image_detection import ImageDetectionTab
        from video_detection import VideoDetectionTab
        from camera_detection import CameraDetectionTab
        from detection_history import DetectionHistoryTab
        from model_management import ModelManagementTab
        from metrics_display import MetricsDisplayTab
    print("All tabs imported successfully")
except Exception as e:
    # 如果导入失败，创建占位符类
    print(f"Error importing tabs: {e}")
    from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
    from PyQt5.QtCore import Qt
    
    class PlaceholderTab(QWidget):
        def __init__(self, name):
            super().__init__()
            layout = QVBoxLayout()
            label = QLabel(f"{name} 模块加载失败\n缺少必要的依赖库")
            label.setAlignment(Qt.AlignCenter)
            layout.addWidget(label)
            self.setLayout(layout)
    
    ImageDetectionTab = lambda: PlaceholderTab("图片检测")
    VideoDetectionTab = lambda: PlaceholderTab("视频检测")
    CameraDetectionTab = lambda: PlaceholderTab("摄像头检测")
    DetectionHistoryTab = lambda: PlaceholderTab("检测历史")
    ModelManagementTab = lambda: PlaceholderTab("模型管理")
    MetricsDisplayTab = lambda: PlaceholderTab("指标展示")
    print("Created placeholder tabs")

class MainWindow(QMainWindow):
    def __init__(self, username):
        super().__init__()
        self.setWindowTitle("火灾检测系统")
        self.setGeometry(100, 100, 1200, 800)
        self.username = username
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a2e;
            }
            QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #0f3460;
                color: #ffffff;
                border: none;
                border-radius: 5px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #16213e;
            }
            QPushButton:disabled {
                background-color: #16213e;
                color: #888888;
            }
            QTabWidget {
                background-color: #1a1a2e;
                color: #ffffff;
                min-height: 600px;
            }
            QTabBar::tab {
                background-color: #16213e;
                color: #ffffff;
                padding: 12px 20px;
                border-radius: 5px 5px 0 0;
            }
            QTabBar::tab:selected {
                background-color: #0f3460;
            }
            QLineEdit {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 3px;
                padding: 5px;
            }
            QSlider {
                background-color: #16213e;
            }
            QSlider::groove:horizontal {
                border: 1px solid #0f3460;
                height: 8px;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background-color: #0f3460;
                border: 1px solid #0f3460;
                width: 16px;
                height: 16px;
                border-radius: 8px;
            }
            QTreeWidget {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
            }
            QTreeWidget::item {
                background-color: #16213e;
                color: #ffffff;
            }
            QTreeWidget::item:selected {
                background-color: #0f3460;
            }
            QTableWidget {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
            }
            QTableWidget::item {
                background-color: #16213e;
                color: #ffffff;
            }
            QTableWidget::item:selected {
                background-color: #0f3460;
            }
            QHeaderView::section {
                background-color: #0f3460;
                color: #ffffff;
                padding: 5px;
                border: 1px solid #16213e;
            }
            QGroupBox {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
                margin-top: 10px;
            }
            QGroupBox::title {
                color: #ffffff;
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 10px;
                top: -7px;
                left: 10px;
                background-color: #16213e;
            }
        """)
        
        # 创建中央控件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QHBoxLayout()
        
        # 创建左侧导航栏
        sidebar = QWidget()
        sidebar.setMinimumWidth(180)
        sidebar.setMaximumWidth(200)
        sidebar.setStyleSheet("background-color: #16213e;")
        
        sidebar_layout = QVBoxLayout()
        
        # 系统标题
        title_label = QLabel("火灾检测系统")
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #ffffff; margin: 20px 0; text-align: center;")
        sidebar_layout.addWidget(title_label)
        
        # YOLOv8 标识
        yolo_label = QLabel("YOLOv8")
        yolo_label.setFont(QFont("Arial", 10))
        yolo_label.setStyleSheet("color: #4cc9f0; margin-bottom: 20px; text-align: center;")
        sidebar_layout.addWidget(yolo_label)
        
        # 导航按钮
        nav_buttons = [
            ("图片识别", "image"),
            ("视频识别", "video"),
            ("摄像头识别", "camera"),
            ("检测历史", "history"),
            ("模型管理", "model"),
            ("指标展示", "metrics")
        ]
        
        # 尝试导入 QButtonGroup
        try:
            from PyQt6.QtWidgets import QButtonGroup
        except ImportError:
            from PyQt5.QtWidgets import QButtonGroup
        
        self.nav_button_group = QButtonGroup()
        self.nav_buttons = []
        
        for text, tag in nav_buttons:
            button = QPushButton(text)
            button.setStyleSheet("""
                QPushButton {
                    background-color: #16213e;
                    color: #ffffff;
                    border: 1px solid #0f3460;
                    border-left: 3px solid #4cc9f0;
                    padding: 12px 15px;
                    text-align: left;
                    margin: 2px 0;
                    border-radius: 0;
                }
                QPushButton:hover {
                    background-color: #0f3460;
                }
                QPushButton:checked {
                    background-color: #0f3460;
                    border-left: 3px solid #4cc9f0;
                }
            """)
            button.setCheckable(True)
            button.setObjectName(tag)
            button.setMinimumHeight(40)
            self.nav_button_group.addButton(button)
            self.nav_buttons.append(button)
            sidebar_layout.addWidget(button)
        
        # 底部用户信息
        sidebar_layout.addStretch()
        
        user_label = QLabel(f"admin")
        user_label.setFont(QFont("Arial", 12))
        user_label.setStyleSheet("color: #ffffff; margin: 10px;")
        sidebar_layout.addWidget(user_label)
        
        logout_button = QPushButton("退出登录")
        logout_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: #ffffff;
                border: none;
                border-radius: 3px;
                padding: 8px;
                margin: 10px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_button.clicked.connect(self.logout)
        sidebar_layout.addWidget(logout_button)
        
        sidebar.setLayout(sidebar_layout)
        main_layout.addWidget(sidebar)
        
        # 创建右侧内容区域
        content_area = QWidget()
        content_layout = QVBoxLayout()
        
        # 顶部栏
        top_bar = QWidget()
        top_bar.setStyleSheet("background-color: #6c5ce7;")
        top_bar_layout = QHBoxLayout()
        
        self.content_title = QLabel("指标展示")
        self.content_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.content_title.setStyleSheet("color: #ffffff; margin: 10px;")
        top_bar_layout.addWidget(self.content_title)
        
        top_bar_layout.addStretch()
        
        top_bar.setLayout(top_bar_layout)
        content_layout.addWidget(top_bar)
        
        # 内容区域
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget {
                background-color: #1a1a2e;
                color: #ffffff;
                min-height: 600px;
            }
            QTabBar::tab {
                background-color: #16213e;
                color: #ffffff;
                padding: 12px 20px;
                border-radius: 5px 5px 0 0;
            }
            QTabBar::tab:selected {
                background-color: #0f3460;
            }
        """)
        
        # 添加各个标签页
        try:
            # 直接创建标签页，即使导入失败也会使用占位符
            self.image_tab = ImageDetectionTab()
            self.video_tab = VideoDetectionTab()
            self.camera_tab = CameraDetectionTab()
            self.history_tab = DetectionHistoryTab()
            self.model_tab = ModelManagementTab()
            self.metrics_tab = MetricsDisplayTab()
            
            self.tab_widget.addTab(self.image_tab, "图片识别")
            self.tab_widget.addTab(self.video_tab, "视频识别")
            self.tab_widget.addTab(self.camera_tab, "摄像头识别")
            self.tab_widget.addTab(self.history_tab, "检测历史")
            self.tab_widget.addTab(self.model_tab, "模型管理")
            self.tab_widget.addTab(self.metrics_tab, "指标展示")
            
        except Exception as e:
            print(f"Error creating tabs: {e}")
            import traceback
            traceback.print_exc()
        
        content_layout.addWidget(self.tab_widget)
        content_area.setLayout(content_layout)
        main_layout.addWidget(content_area)
        
        central_widget.setLayout(main_layout)
        
        # 连接信号
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        self.nav_button_group.buttonClicked.connect(self.on_nav_button_clicked)
        
        # 默认选中第一个标签页
        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)
            self.tab_widget.setCurrentIndex(0)
            self.content_title.setText("图片识别")
    
    def on_tab_changed(self, index):
        """标签页切换时更新导航按钮状态和标题"""
        if index < len(self.nav_buttons):
            self.nav_buttons[index].setChecked(True)
            # 更新顶部栏标题
            tab_titles = ["图片识别", "视频识别", "摄像头识别", "检测历史", "模型管理", "指标展示"]
            if index < len(tab_titles):
                self.content_title.setText(tab_titles[index])
    
    def on_nav_button_clicked(self, button):
        """导航按钮点击时切换标签页"""
        tag = button.objectName()
        tab_index = {
            "image": 0,
            "video": 1,
            "camera": 2,
            "history": 3,
            "model": 4,
            "metrics": 5
        }.get(tag, 0)
        self.tab_widget.setCurrentIndex(tab_index)
        # 更新顶部栏标题
        tab_titles = ["图片识别", "视频识别", "摄像头识别", "检测历史", "模型管理", "指标展示"]
        if tab_index < len(tab_titles):
            self.content_title.setText(tab_titles[tab_index])
    
    def logout(self):
        """退出登录"""
        try:
            from ui.login_window import LoginWindow
        except ImportError:
            import sys
            sys.path.append('ui')
            from login_window import LoginWindow
        
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()
