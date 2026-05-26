import sys
import os
import traceback

# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QApplication, QMainWindow
    from ui.login_window import LoginWindow
    from ui.main_window import MainWindow
    print("Using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QApplication, QMainWindow
        # 修改导入
        import sys
        sys.path.append('ui')
        from login_window import LoginWindow
        from main_window import MainWindow
        print("Using PyQt5")
    except ImportError as e:
        print(f"Error: PyQt6 or PyQt5 not installed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    try:
        # 设置应用样式
        os.environ['QT_STYLE_OVERRIDE'] = 'Fusion'
        
        # 创建应用实例
        app = QApplication(sys.argv)
        
        # 直接创建主窗口，跳过登录
        print("Creating MainWindow...")
        main_window = MainWindow("admin")
        
        # 检查标签页
        tab_count = main_window.tab_widget.count()
        print(f"Tab count: {tab_count}")
        
        for i in range(tab_count):
            tab_name = main_window.tab_widget.tabText(i)
            print(f"Tab {i}: {tab_name}")
        
        # 检查图片检测标签页
        print("Checking image detection tab...")
        image_tab = main_window.image_tab
        
        # 检查图片检测标签页中的按钮
        if hasattr(image_tab, 'open_button'):
            print("Open button found")
        else:
            print("Open button not found")
        
        if hasattr(image_tab, 'detect_button'):
            print("Detect button found")
        else:
            print("Detect button not found")
        
        if hasattr(image_tab, 'export_image_button'):
            print("Export image button found")
        else:
            print("Export image button not found")
        
        if hasattr(image_tab, 'export_csv_button'):
            print("Export CSV button found")
        else:
            print("Export CSV button not found")
        
        if hasattr(image_tab, 'clear_button'):
            print("Clear button found")
        else:
            print("Clear button not found")
        
        # 显示主窗口
        main_window.show()
        print("MainWindow shown")
        
        # 运行应用
        sys.exit(app.exec_())
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        sys.exit(1)