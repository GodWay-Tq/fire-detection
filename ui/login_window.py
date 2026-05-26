# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QTabWidget
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont
    print("Login window using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QTabWidget
        from PyQt5.QtCore import Qt
        from PyQt5.QtGui import QFont
        print("Login window using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        import sys
        sys.exit(1)
import json
import os

class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("火灾检测系统 - 登录")
        self.setGeometry(400, 200, 400, 300)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a1a2e;
            }
            QLabel {
                color: #ffffff;
                font-size: 14px;
            }
            QLineEdit {
                background-color: #16213e;
                color: #ffffff;
                border: 1px solid #0f3460;
                border-radius: 5px;
                padding: 8px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0f3460;
                color: #ffffff;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #16213e;
            }
            QTabWidget {
                background-color: #1a1a2e;
                color: #ffffff;
            }
            QTabBar::tab {
                background-color: #16213e;
                color: #ffffff;
                padding: 10px;
                border-radius: 5px 5px 0 0;
            }
            QTabBar::tab:selected {
                background-color: #0f3460;
            }
        """)
        
        # 初始化用户数据
        self.users_file = 'config/users.json'
        self.init_users()
        
        # 创建中央控件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建布局
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        # 创建标题
        title_label = QLabel("火灾检测系统")
        title_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # 登录标签页
        login_tab = QWidget()
        login_layout = QVBoxLayout()
        login_tab.setLayout(login_layout)
        
        # 用户名输入
        username_label = QLabel("用户名:")
        login_layout.addWidget(username_label)
        self.username_input = QLineEdit()
        login_layout.addWidget(self.username_input)
        
        # 密码输入
        password_label = QLabel("密码:")
        login_layout.addWidget(password_label)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        login_layout.addWidget(self.password_input)
        
        # 登录按钮
        login_button = QPushButton("登录")
        login_button.clicked.connect(self.login)
        login_layout.addWidget(login_button)
        
        # 注册标签页
        register_tab = QWidget()
        register_layout = QVBoxLayout()
        register_tab.setLayout(register_layout)
        
        # 注册用户名输入
        register_username_label = QLabel("用户名:")
        register_layout.addWidget(register_username_label)
        self.register_username_input = QLineEdit()
        register_layout.addWidget(self.register_username_input)
        
        # 注册密码输入
        register_password_label = QLabel("密码:")
        register_layout.addWidget(register_password_label)
        self.register_password_input = QLineEdit()
        self.register_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        register_layout.addWidget(self.register_password_input)
        
        # 确认密码输入
        confirm_password_label = QLabel("确认密码:")
        register_layout.addWidget(confirm_password_label)
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        register_layout.addWidget(self.confirm_password_input)
        
        # 注册按钮
        register_button = QPushButton("注册")
        register_button.clicked.connect(self.register)
        register_layout.addWidget(register_button)
        
        # 添加标签页
        self.tab_widget.addTab(login_tab, "登录")
        self.tab_widget.addTab(register_tab, "注册")
    
    def init_users(self):
        """初始化用户数据"""
        if not os.path.exists('config'):
            os.makedirs('config')
        
        if not os.path.exists(self.users_file):
            # 创建默认管理员用户
            default_users = {
                "admin": "admin123"
            }
            with open(self.users_file, 'w') as f:
                json.dump(default_users, f)
    
    def load_users(self):
        """加载用户数据"""
        with open(self.users_file, 'r') as f:
            return json.load(f)
    
    def save_users(self, users):
        """保存用户数据"""
        with open(self.users_file, 'w') as f:
            json.dump(users, f)
    
    def login(self):
        """登录功能"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "警告", "请输入用户名和密码")
            return
        
        users = self.load_users()
        if username in users and users[username] == password:
            QMessageBox.information(self, "成功", f"欢迎回来，{username}！")
            # 关闭登录窗口，打开主窗口
            print("登录成功，准备打开主窗口")
            try:
                print("尝试从 ui.main_window 导入 MainWindow")
                from ui.main_window import MainWindow
                print("导入成功")
            except ImportError as e:
                print(f"导入失败: {e}")
                try:
                    print("尝试从 main_window 导入 MainWindow")
                    from main_window import MainWindow
                    print("导入成功")
                except ImportError as e:
                    print(f"导入失败: {e}")
                    import sys
                    print("添加 ui 到 sys.path")
                    sys.path.append('ui')
                    print("再次尝试导入")
                    from main_window import MainWindow
                    print("导入成功")
            print("创建 MainWindow 实例")
            self.main_window = MainWindow(username)
            print("显示主窗口")
            self.main_window.show()
            print("关闭登录窗口")
            self.close()
        else:
            QMessageBox.error(self, "错误", "用户名或密码错误")
    
    def register(self):
        """注册功能"""
        username = self.register_username_input.text().strip()
        password = self.register_password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        
        if not username or not password or not confirm_password:
            QMessageBox.warning(self, "警告", "请填写所有字段")
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, "警告", "两次输入的密码不一致")
            return
        
        users = self.load_users()
        if username in users:
            QMessageBox.error(self, "错误", "用户名已存在")
            return
        
        users[username] = password
        self.save_users(users)
        QMessageBox.information(self, "成功", "注册成功！请登录")
        self.tab_widget.setCurrentIndex(0)  # 切换到登录标签页
