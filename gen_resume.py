"""
Generate resume project experience document (D:\resume_project.docx)
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

doc = Document()

# Page setup - A4
for section in doc.sections:
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# -- Style setup --
style = doc.styles['Normal']
style.font.name = '微软雅黑'
style.font.size = Pt(10.5)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.space_before = Pt(0)
style.paragraph_format.line_spacing = 1.25

# Heading styles
for level, (name, size) in enumerate([('Heading 1', 16), ('Heading 2', 13), ('Heading 3', 11.5)], 1):
    h = doc.styles[name]
    h.font.name = '微软雅黑'
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = RGBColor(0x1a, 0x1a, 0x1a)
    h.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    h.paragraph_format.space_before = Pt(10 if level > 1 else 16)
    h.paragraph_format.space_after = Pt(4)

def add_run(para, text, bold=False, size=10.5, color=None, font_name=None):
    r = para.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.font.name = font_name or '微软雅黑'
    r.element.rPr.rFonts.set(qn('w:eastAsia'), font_name or '微软雅黑')
    if color:
        r.font.color.rgb = RGBColor(*color)
    return r

def add_para(text, bold=False, size=10.5, indent=False, spacing_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(spacing_after)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    add_run(p, text, bold=bold, size=size)
    return p

def add_bullet(text, level=0):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.74 + level * 0.5)
    p.paragraph_format.first_line_indent = Cm(-0.37)
    add_run(p, '• ', size=10)
    add_run(p, text, size=10)
    return p

def add_divider():
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '4')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '999999')
    pBdr.append(bottom)
    pPr.append(pBdr)

# ================================================================
# TITLE BLOCK (像简历头部)
# ================================================================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_after = Pt(2)
add_run(title, '裴洪波', bold=True, size=22)

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.paragraph_format.space_after = Pt(8)
add_run(info, '计算机与网络工程学院 | 智能科学与技术 | 2026届本科', size=10, color=(100, 100, 100))

add_divider()

# ================================================================
# SECTION: 项目经历
# ================================================================
doc.add_heading('项目经历', level=1)

# ---------- Project Entry ----------
# Header line: project name + date
header = doc.add_paragraph()
header.paragraph_format.space_after = Pt(2)
add_run(header, '基于深度学习的火灾图像检测系统', bold=True, size=13)
add_run(header, '  |  毕业设计', size=10, color=(100, 100, 100))
# Use tab for right-aligned date
add_run(header, '\t\t2025.12 - 2026.05', size=10, color=(100, 100, 100))

add_para('项目描述', bold=True, size=11)
add_para(
    '设计并实现了一个完整的火灾图像实时检测系统。基于 YOLOv8 深度学习目标检测算法，'
    '实现了对火焰（Fire）和烟雾（Smoke）的自动识别。系统采用 PyQt5 构建桌面 GUI，'
    '支持静态图像、本地视频和摄像头实时流三种检测模式，具备用户认证、检测历史管理、'
    '模型参数可视化配置、训练指标展示等功能。该项目为本科毕业设计，独立完成全部工作。',
    size=10, indent=True
)

add_para('技术栈', bold=True, size=11)
add_para('后端/算法：Python | Ultralytics YOLOv8 | OpenCV | NumPy | Pandas | PyTorch', size=10)
add_para('前端/界面：PyQt5 (兼容 PyQt6) | QSS 样式表 | Matplotlib 图表嵌入', size=10)
add_para('数据/存储：JSON 原子读写 | YOLO 数据集格式 | CSV 导出 | 多编码容错', size=10)
add_para('工具/平台：Git | Kaggle/Roboflow 数据集 | RTX3050 GPU 训练 | PyCharm', size=10)

add_para('主要工作', bold=True, size=11)

add_bullet('数据工程：从 Kaggle/Roboflow 平台获取并整理火灾图像数据集（10,649 张，27,000+ 标注样本），'
           '设计数据增强策略（Mosaic 拼接、HSV 色彩扰动、几何变换），解决类别不平衡问题。')

add_bullet('模型训练与优化：使用 YOLOv8n 轻量模型训练 200 个 epoch（RTX3050, ~13h），'
           '采用余弦退火学习率调度 + SGD 优化器（动量 0.937）+ AMP 混合精度训练。'
           '经过 18 轮迭代实验（YOLOv8n→YOLOv8m，CPU→GPU），最终模型 mAP50 达 56.2%，'
           '火焰识别置信度最高 0.87。')

add_bullet('目标检测算法理解：深入掌握 YOLOv8 网络架构——CSPDarknet53 骨干网络（C2f+SPPF）、'
           'PAN-FPN 双向特征金字塔、Anchor-Free 解耦检测头、CIoU+DFL 复合损失函数。')

add_bullet('桌面应用开发：使用 PyQt5 框架构建 6 大功能模块（图像/视频/摄像头检测、历史记录、'
           '模型管理、指标可视化），采用侧边栏导航布局 + 深色主题 QSS 样式，实现信号槽驱动的异步通信。')

add_bullet('多线程性能优化：通过 QTimer 定时器 + 检测间隔/跳帧策略实现视频流高效处理，'
           '实测帧率 21.3 FPS（单帧延迟 46.9ms < 100ms 感知阈值），满足实时检测需求。')

add_bullet('工程可靠性设计：实现 JSON 原子写入（临时文件 → 校验 → rename）+ 多编码容错读取 + '
           '文件损坏自动备份机制；跨 PyQt5/6 版本兼容适配；模型 fallback 链加载策略。')

add_para('项目成果', bold=True, size=11)

add_bullet('火焰识别准确率 85%（混淆矩阵），最高置信度 0.87；烟雾识别准确率 80%。')
add_bullet('系统在非火灾场景（风景照）下零误报，验证了良好的泛化能力。')
add_bullet('完整原型系统可运行，支持图片/视频/摄像头三种检测模式，检测结果可导出为 PNG/CSV。')
add_bullet('撰写了约 2 万字的毕业设计论文，完成答辩。')

add_divider()

# ================================================================
# SECTION: 专业技能总结（辅助）
# ================================================================
doc.add_heading('相关技能', level=1)

skills = [
    ('编程语言', 'Python（主要），熟悉 C/C++ 基础'),
    ('深度学习', 'YOLO 系列目标检测、CNN、迁移学习、数据增强、mAP/PR/F1 模型评估'),
    ('计算机视觉', 'OpenCV 图像处理、视频流处理、BGR/RGB 色彩空间转换、边界框绘制'),
    ('GUI 开发', 'PyQt5/6 桌面应用开发、信号槽机制、多线程（QThread/QTimer）、QSS 样式'),
    ('数据处理', 'NumPy、Pandas、Matplotlib/Seaborn 可视化、JSON/CSV/YAML 文件处理'),
    ('工程能力', '原子 I/O、容错设计、版本兼容适配、模型训练迭代实验管理'),
]

for name, content in skills:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    add_run(p, f'{name}：', bold=True, size=10)
    add_run(p, content, size=10)

# ================================================================
# Save
# ================================================================
output_path = r'D:\resume_project.docx'
doc.save(output_path)
print(f'Saved to: {output_path}')
print(f'Size: {os.path.getsize(output_path)} bytes')
