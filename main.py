import sys
import os

# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QApplication
    from ui.login_window import LoginWindow
    print("Using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QApplication
        # 修改 login_window 中的导入
        import sys
        sys.path.append('ui')
        from login_window import LoginWindow
        print("Using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        sys.exit(1)

if __name__ == '__main__':
    # 设置应用样式
    os.environ['QT_STYLE_OVERRIDE'] = 'Fusion'
    
    # 创建应用实例
    app = QApplication(sys.argv)
    
    # 创建登录窗口
    login_window = LoginWindow()
    login_window.show()
    
    # 运行应用
    sys.exit(app.exec_())