# 尝试导入 PyQt6，如果失败则导入 PyQt5
try:
    from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget, QGroupBox, \
        QGridLayout, QScrollArea, QFileDialog
    from PyQt6.QtCore import Qt

    print("Metrics display using PyQt6")
except ImportError:
    try:
        from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget, QGroupBox, \
            QGridLayout, QScrollArea, QFileDialog
        from PyQt5.QtCore import Qt

        print("Metrics display using PyQt5")
    except ImportError:
        print("Error: PyQt6 or PyQt5 not installed")
        import sys

        sys.exit(1)

import os
import re

# 尝试导入数据处理和可视化库
try:
    import pandas as pd
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    import numpy as np

    # 设置中文字体支持
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

    DATA_LIBS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: 数据处理和可视化库导入失败：{e}")
    DATA_LIBS_AVAILABLE = False


class MetricsDisplayTab(QWidget):
    def __init__(self):
        super().__init__()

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
                padding: 8px 12px;
                font-size: 14px;
                min-height: 30px;
            }
            QPushButton:hover {
                background-color: #16213e;
            }
            QPushButton:pressed {
                background-color: #0c284d;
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
            QTabWidget::pane {
                border: none;
                background-color: #1a1a2e;
            }
            QTabBar::tab {
                background-color: #16213e;
                color: #ffffff;
                padding: 10px 15px;
                border-radius: 5px 5px 0 0;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #0f3460;
            }
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background: #1a1a2e;
                width: 14px;
                border-radius: 7px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #0f3460;
                border-radius: 7px;
                min-height: 30px;
                border: 2px solid #1a1a2e;
            }
            QScrollBar::handle:vertical:hover {
                background: #16213e;
            }
            QScrollBar::handle:vertical:pressed {
                background: #4cc9f0;
            }
            QScrollBar::add-line:vertical {
                height: 0px;
            }
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
        """)

        # 创建布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)

        # 标题
        title_label = QLabel("训练结果可视化")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #4cc9f0; padding: 5px;")
        main_layout.addWidget(title_label)

        # 训练记录信息
        self.record_info_label = QLabel("训练记录：未加载")
        self.record_info_label.setStyleSheet("font-size: 14px; color: #f1faee; padding: 5px;")
        main_layout.addWidget(self.record_info_label)

        # 按钮布局
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        # 重新加载按钮
        reload_button = QPushButton("自动加载最新结果")
        reload_button.clicked.connect(self.load_metrics)
        button_layout.addWidget(reload_button)

        # 手动选择按钮
        select_button = QPushButton("手动选择训练目录")
        select_button.clicked.connect(self.select_training_dir)
        button_layout.addWidget(select_button)

        # 清空按钮
        clear_button = QPushButton("清空显示")
        clear_button.clicked.connect(self.clear_display)
        button_layout.addWidget(clear_button)

        main_layout.addLayout(button_layout)

        # 标签页
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #1a1a2e;
            }
        """)

        # 训练曲线标签页
        self.curves_tab = QWidget()
        self.curves_layout = QVBoxLayout()
        self.curves_layout.setContentsMargins(10, 10, 10, 10)
        self.curves_layout.setSpacing(20)
        self.curves_tab.setLayout(self.curves_layout)

        # 创建滚动区域用于训练曲线
        curves_scroll = QScrollArea()
        curves_scroll.setWidgetResizable(True)
        curves_scroll.setWidget(self.curves_tab)
        curves_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        curves_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        curves_scroll.setStyleSheet("border: none; background-color: transparent;")

        # 指标汇总标签页
        self.summary_tab = QWidget()
        self.summary_layout = QVBoxLayout()
        self.summary_layout.setContentsMargins(10, 10, 10, 10)
        self.summary_layout.setSpacing(20)
        self.summary_tab.setLayout(self.summary_layout)

        # 创建滚动区域用于指标汇总
        summary_scroll = QScrollArea()
        summary_scroll.setWidgetResizable(True)
        summary_scroll.setWidget(self.summary_tab)
        summary_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        summary_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        summary_scroll.setStyleSheet("border: none; background-color: transparent;")

        # 添加标签页（使用滚动区域）
        self.tab_widget.addTab(curves_scroll, "训练曲线")
        self.tab_widget.addTab(summary_scroll, "指标汇总")

        main_layout.addWidget(self.tab_widget)

        # 状态标签
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #4cc9f0; padding: 5px;")
        main_layout.addWidget(self.status_label)

        self.setLayout(main_layout)

        # 自动加载指标
        self.load_metrics()

    def get_latest_results_file(self):
        """查找最新的 results.csv 文件"""
        runs_dir = "runs"
        if os.path.exists(runs_dir):
            detect_dir = os.path.join(runs_dir, "detect")
            if os.path.exists(detect_dir):
                all_dirs = os.listdir(detect_dir)

                num_dirs = []
                other_dirs = []

                for d in all_dirs:
                    full_path = os.path.join(detect_dir, d)
                    if os.path.isdir(full_path):
                        numbers = re.findall(r'\d+', d)
                        if numbers:
                            num = int(numbers[-1])
                            num_dirs.append((num, d))
                        else:
                            mod_time = os.path.getmtime(full_path)
                            other_dirs.append((mod_time, d))

                num_dirs.sort(reverse=True)
                other_dirs.sort(reverse=True)
                sorted_dirs = [d for _, d in num_dirs] + [d for _, d in other_dirs]

                for d in sorted_dirs:
                    results_csv = os.path.join(detect_dir, d, "results.csv")
                    if os.path.exists(results_csv):
                        return results_csv, d

        return None, None

    def load_metrics(self):
        """加载指标"""
        if not DATA_LIBS_AVAILABLE:
            self.status_label.setText(
                "缺少必要的库：pandas, matplotlib, numpy。请安装：pip install pandas matplotlib numpy")
            self.record_info_label.setText("训练记录：未加载 (缺少依赖库)")
            self.clear_curves_display()
            self.clear_summary_display()
            default_label = QLabel("请先安装必要的库：pip install pandas matplotlib numpy")
            default_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            default_label.setStyleSheet("font-size: 16px; color: #f72585;")
            self.curves_layout.addWidget(default_label)
            return

        results_csv, latest_run = self.get_latest_results_file()

        if results_csv and os.path.exists(results_csv):
            try:
                df = pd.read_csv(results_csv)
                self.record_info_label.setText(f"训练记录：{latest_run} 共 {len(df)} 个 epoch")
                self.update_curves(df)
                self.update_summary(df)
                self.status_label.setText("指标加载成功")
                return
            except Exception as e:
                self.status_label.setText(f"加载指标失败：{str(e)}")
                print(f"Error reading CSV file: {e}")
        else:
            self.status_label.setText("未找到训练结果文件 (results.csv)")

        self.show_no_data_message()

    def select_training_dir(self):
        """手动选择训练目录"""
        directory = QFileDialog.getExistingDirectory(
            self,
            "选择训练结果目录",
            "runs/detect" if os.path.exists("runs/detect") else ".",
            QFileDialog.Option.ShowDirsOnly if hasattr(QFileDialog, 'Option') else QFileDialog.ShowDirsOnly
        )

        if directory:
            results_csv = os.path.join(directory, "results.csv")
            if os.path.exists(results_csv):
                try:
                    df = pd.read_csv(results_csv)
                    dir_name = os.path.basename(directory)
                    self.record_info_label.setText(f"训练记录：{dir_name} 共 {len(df)} 个 epoch")
                    self.update_curves(df)
                    self.update_summary(df)
                    self.status_label.setText(f"已加载：{dir_name}")
                except Exception as e:
                    self.status_label.setText(f"加载指标失败：{str(e)}")
                    print(f"Error reading selected CSV file: {e}")
            else:
                self.status_label.setText("该目录下没有找到 results.csv 文件")

    def clear_display(self):
        """清空显示"""
        self.clear_curves_display()
        self.clear_summary_display()
        self.record_info_label.setText("训练记录：未加载")
        self.status_label.setText("显示已清空")

    def clear_curves_display(self):
        """清空训练曲线显示"""
        while self.curves_layout.count() > 0:
            item = self.curves_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def clear_summary_display(self):
        """清空指标汇总显示"""
        while self.summary_layout.count() > 0:
            item = self.summary_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def show_no_data_message(self):
        """显示无数据消息"""
        self.clear_curves_display()
        self.clear_summary_display()

        default_label = QLabel("未找到训练结果数据\n请先运行训练脚本生成 results.csv 文件")
        default_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        default_label.setStyleSheet("font-size: 16px; color: #f72585;")
        self.curves_layout.addWidget(default_label)

        default_label2 = QLabel("未找到训练结果数据\n请确认训练已完成并生成了结果文件")
        default_label2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        default_label2.setStyleSheet("font-size: 16px; color: #f72585;")
        self.summary_layout.addWidget(default_label2)

    def update_curves(self, df):
        """更新训练曲线"""
        self.clear_curves_display()

        if df.empty:
            no_data_label = QLabel("数据为空")
            no_data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.curves_layout.addWidget(no_data_label)
            return

        try:
            has_box_loss = 'train/box_loss' in df.columns and 'val/box_loss' in df.columns
            has_obj_loss = 'train/obj_loss' in df.columns and 'val/obj_loss' in df.columns
            has_cls_loss = 'train/cls_loss' in df.columns and 'val/cls_loss' in df.columns
            has_map50 = 'metrics/mAP50(B)' in df.columns
            has_map50_95 = 'metrics/mAP50-95(B)' in df.columns
            has_precision = 'metrics/precision(B)' in df.columns
            has_recall = 'metrics/recall(B)' in df.columns

            charts_count = 0
            if has_box_loss: charts_count += 1
            if has_obj_loss: charts_count += 1
            if has_cls_loss: charts_count += 1
            if has_map50 or has_map50_95: charts_count += 1
            if (has_precision or has_recall) and charts_count < 4: charts_count += 1

            if charts_count <= 1:
                nrows, ncols = 1, 1
            elif charts_count <= 2:
                nrows, ncols = 1, 2
            elif charts_count <= 4:
                nrows, ncols = 2, 2
            else:
                nrows, ncols = 3, 2

            figsize_width = 8 * ncols
            figsize_height = 6 * nrows
            fig, axes = plt.subplots(nrows, ncols, figsize=(figsize_width, figsize_height))
            fig.patch.set_facecolor('#1a1a2e')

            if nrows == 1 and ncols == 1:
                axes = np.array([[axes]])
            elif nrows == 1 or ncols == 1:
                axes = axes.reshape(nrows, ncols)

            colors = {
                'train': '#4cc9f0',
                'val': '#f72585'
            }

            plot_idx = 0

            if has_box_loss:
                row = plot_idx // ncols
                col = plot_idx % ncols
                axes[row, col].plot(df['epoch'], df['train/box_loss'], label='Train Box Loss',
                                  color=colors['train'], linewidth=2)
                axes[row, col].plot(df['epoch'], df['val/box_loss'], label='Val Box Loss',
                                  color=colors['val'], linewidth=2)
                axes[row, col].set_title('边界框损失', color='#ffffff', fontsize=12)
                axes[row, col].set_xlabel('Epoch', color='#ffffff')
                axes[row, col].set_ylabel('Loss', color='#ffffff')
                axes[row, col].legend()
                axes[row, col].grid(True, alpha=0.3)
                axes[row, col].tick_params(color='#ffffff', labelcolor='#ffffff')
                axes[row, col].spines['bottom'].set_color('#ffffff')
                axes[row, col].spines['left'].set_color('#ffffff')
                plot_idx += 1

            if has_obj_loss:
                row = plot_idx // ncols
                col = plot_idx % ncols
                axes[row, col].plot(df['epoch'], df['train/obj_loss'], label='Train Obj Loss',
                                  color=colors['train'], linewidth=2)
                axes[row, col].plot(df['epoch'], df['val/obj_loss'], label='Val Obj Loss',
                                  color=colors['val'], linewidth=2)
                axes[row, col].set_title('目标损失', color='#ffffff', fontsize=12)
                axes[row, col].set_xlabel('Epoch', color='#ffffff')
                axes[row, col].set_ylabel('Loss', color='#ffffff')
                axes[row, col].legend()
                axes[row, col].grid(True, alpha=0.3)
                axes[row, col].tick_params(color='#ffffff', labelcolor='#ffffff')
                axes[row, col].spines['bottom'].set_color('#ffffff')
                axes[row, col].spines['left'].set_color('#ffffff')
                plot_idx += 1

            if has_cls_loss:
                row = plot_idx // ncols
                col = plot_idx % ncols
                axes[row, col].plot(df['epoch'], df['train/cls_loss'], label='Train Cls Loss',
                                  color=colors['train'], linewidth=2)
                axes[row, col].plot(df['epoch'], df['val/cls_loss'], label='Val Cls Loss',
                                  color=colors['val'], linewidth=2)
                axes[row, col].set_title('分类损失', color='#ffffff', fontsize=12)
                axes[row, col].set_xlabel('Epoch', color='#ffffff')
                axes[row, col].set_ylabel('Loss', color='#ffffff')
                axes[row, col].legend()
                axes[row, col].grid(True, alpha=0.3)
                axes[row, col].tick_params(color='#ffffff', labelcolor='#ffffff')
                axes[row, col].spines['bottom'].set_color('#ffffff')
                axes[row, col].spines['left'].set_color('#ffffff')
                plot_idx += 1

            if has_map50 or has_map50_95:
                row = plot_idx // ncols
                col = plot_idx % ncols
                if has_map50 and has_map50_95:
                    axes[row, col].plot(df['epoch'], df['metrics/mAP50(B)'], label='mAP@0.5',
                                      color=colors['train'], linewidth=2)
                    axes[row, col].plot(df['epoch'], df['metrics/mAP50-95(B)'], label='mAP@0.5:0.95',
                                      color=colors['val'], linewidth=2)
                elif has_map50:
                    axes[row, col].plot(df['epoch'], df['metrics/mAP50(B)'], label='mAP@0.5',
                                      color=colors['train'], linewidth=2)
                else:
                    axes[row, col].plot(df['epoch'], df['metrics/mAP50-95(B)'], label='mAP@0.5:0.95',
                                      color=colors['val'], linewidth=2)
                axes[row, col].set_title('mAP 曲线', color='#ffffff', fontsize=12)
                axes[row, col].set_xlabel('Epoch', color='#ffffff')
                axes[row, col].set_ylabel('mAP', color='#ffffff')
                axes[row, col].legend()
                axes[row, col].grid(True, alpha=0.3)
                axes[row, col].tick_params(color='#ffffff', labelcolor='#ffffff')
                axes[row, col].spines['bottom'].set_color('#ffffff')
                axes[row, col].spines['left'].set_color('#ffffff')
                plot_idx += 1

            if has_precision or has_recall:
                row = plot_idx // ncols
                col = plot_idx % ncols
                if has_precision and has_recall:
                    axes[row, col].plot(df['epoch'], df['metrics/precision(B)'], label='Precision',
                                      color=colors['train'], linewidth=2)
                    axes[row, col].plot(df['epoch'], df['metrics/recall(B)'], label='Recall',
                                      color=colors['val'], linewidth=2)
                elif has_precision:
                    axes[row, col].plot(df['epoch'], df['metrics/precision(B)'], label='Precision',
                                      color=colors['train'], linewidth=2)
                else:
                    axes[row, col].plot(df['epoch'], df['metrics/recall(B)'], label='Recall',
                                      color=colors['val'], linewidth=2)
                axes[row, col].set_title('精确率/召回率', color='#ffffff', fontsize=12)
                axes[row, col].set_xlabel('Epoch', color='#ffffff')
                axes[row, col].set_ylabel('Score', color='#ffffff')
                axes[row, col].legend()
                axes[row, col].grid(True, alpha=0.3)
                axes[row, col].tick_params(color='#ffffff', labelcolor='#ffffff')
                axes[row, col].spines['bottom'].set_color('#ffffff')
                axes[row, col].spines['left'].set_color('#ffffff')
                plot_idx += 1

            for idx in range(plot_idx, nrows * ncols):
                row = idx // ncols
                col = idx % ncols
                axes[row, col].set_visible(False)

            fig.tight_layout(pad=5.0, h_pad=4.0, w_pad=4.0)

            canvas = FigureCanvas(fig)
            self.curves_layout.addWidget(canvas)

        except Exception as e:
            error_label = QLabel(f"绘制曲线时出错：{str(e)}")
            error_label.setStyleSheet("color: #f72585;")
            self.curves_layout.addWidget(error_label)
            print(f"Error plotting curves: {e}")

    def update_summary(self, df):
        """更新指标汇总"""
        self.clear_summary_display()

        if df.empty:
            no_data_label = QLabel("数据为空")
            no_data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.summary_layout.addWidget(no_data_label)
            return

        try:
            final_epoch = df.iloc[-1]

            # 创建柱状图
            fig, ax = plt.subplots(figsize=(10, 6))
            fig.patch.set_facecolor('#1a1a2e')
            ax.set_facecolor('#1a1a2e')

            # 准备数据
            metrics = [
                ('mAP50(B)', 'metrics/mAP50(B)'),
                ('mAP50-95(B)', 'metrics/mAP50-95(B)'),
                ('Precision', 'metrics/precision(B)'),
                ('Recall', 'metrics/recall(B)'),
            ]

            labels = []
            values = []
            colors_list = ['#4cc9f0', '#f72585', '#7209b7', '#4361ee']

            for i, (metric_name, metric_key) in enumerate(metrics):
                if metric_key in final_epoch:
                    value = final_epoch[metric_key]
                    labels.append(metric_name)
                    values.append(value * 100)  # 转换为百分比

            # 绘制柱状图
            if labels:
                bars = ax.bar(labels, values, color=colors_list[:len(labels)], edgecolor='white', linewidth=2)

                # 设置标题和标签
                ax.set_title('最终 Epoch 性能指标', color='#ffffff', fontsize=14, fontweight='bold', pad=20)
                ax.set_ylabel('百分比 (%)', color='#ffffff', fontsize=12)
                ax.set_ylim(0, 100)

                # 设置刻度颜色
                ax.tick_params(axis='x', colors='#ffffff', labelsize=10)
                ax.tick_params(axis='y', colors='#ffffff', labelsize=10)

                # 设置边框颜色
                ax.spines['bottom'].set_color('#ffffff')
                ax.spines['left'].set_color('#ffffff')
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)

                # 在柱子上方添加数值标签
                for bar, value in zip(bars, values):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{value:.1f}%',
                           ha='center', va='bottom', color='#ffffff', fontsize=10, fontweight='bold')

                # 添加网格线
                ax.yaxis.grid(True, alpha=0.3, color='#ffffff', linestyle='--', linewidth=0.5)
                ax.set_axisbelow(True)

            plt.tight_layout()

            # 创建画布并添加到布局
            canvas = FigureCanvas(fig)
            self.summary_layout.addWidget(canvas)

            # 添加训练信息
            info_group = QGroupBox("训练信息")
            info_layout = QVBoxLayout()
            info_layout.setSpacing(10)

            info_text = QLabel(
                f"训练总 Epoch 数：{len(df)}\n"
                f"最终 Epoch: {final_epoch.get('epoch', len(df))}\n\n"
                f"说明：柱状图展示了模型在最终训练 epoch 的性能指标。\n"
                f"- mAP50：IoU 阈值为 0.5 时的平均精度\n"
                f"- mAP50-95：IoU 阈值从 0.5 到 0.95 的平均精度\n"
                f"- Precision：精确率，预测为正的样本中实际为正的比例\n"
                f"- Recall：召回率，实际为正的样本中被正确预测的比例"
            )
            info_text.setStyleSheet("font-size: 13px; color: #f1faee; line-height: 1.6;")
            info_text.setWordWrap(True)
            info_layout.addWidget(info_text)

            info_group.setLayout(info_layout)
            self.summary_layout.addWidget(info_group)

        except Exception as e:
            error_label = QLabel(f"显示指标汇总时出错：{str(e)}")
            error_label.setStyleSheet("color: #f72585;")
            self.summary_layout.addWidget(error_label)
            print(f"Error displaying summary: {e}")


if __name__ == "__main__":
    import sys

    try:
        from PyQt6.QtWidgets import QApplication
        print("Using PyQt6")
    except ImportError:
        from PyQt5.QtWidgets import QApplication
        print("Using PyQt5")

    app = QApplication(sys.argv)
    window = MetricsDisplayTab()
    window.setWindowTitle("YOLO 训练结果可视化")
    window.resize(1200, 800)
    window.show()
    sys.exit(app.exec())
