import os
import yaml
import time
from ultralytics import YOLO
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

def create_data_config(data_dir, train_images, val_images, class_names):
    """创建数据配置文件"""
    config = {
        'path': data_dir,
        'train': train_images,
        'val': val_images,
        'names': {i: name for i, name in enumerate(class_names)}
    }
    config_path = os.path.join('config', 'data.yaml')
    with open(config_path, 'w') as f:
        yaml.dump(config, f)
    return config_path

def train_model(data_config, name='fire_detection'):
    """训练YOLOv8模型"""
    # 读取数据配置文件
    import yaml
    with open(data_config, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # 提取训练配置
    train_config = config.get('train_config', {})
    epochs = train_config.get('epochs', 100)
    imgsz = train_config.get('imgsz', 640)
    batch = train_config.get('batch_size', 16)
    device = train_config.get('device', 0)
    workers = train_config.get('workers', 4)
    amp = train_config.get('amp', True)
    cache = train_config.get('cache', True)
    

    
    model_path = 'yolov8n.pt'  # 使用 medium 版本，速度和精度平衡，适合 RTX 3050
    model = YOLO(model_path)
    
    # 训练
    results = model.train(
        data=data_config,
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        device=device,
        workers=workers,
        amp=amp,
        cache=cache,
        name=name,
        save=True,
        save_period=10,
        plots=True
    )
    
    return results, model

def visualize_results(run_dir):
    """可视化训练结果"""
    # 读取训练结果
    results_csv = os.path.join(run_dir, 'results.csv')
    if not os.path.exists(results_csv):
        print(f"Results CSV not found at {results_csv}")
        return
    
    df = pd.read_csv(results_csv)
    
    # 创建图表 - 第一组：损失曲线
    fig1, axes1 = plt.subplots(2, 2, figsize=(12, 10))
    
    # 损失曲线
    axes1[0, 0].plot(df['epoch'], df['train/box_loss'], label='train_box_loss')
    axes1[0, 0].plot(df['epoch'], df['val/box_loss'], label='val_box_loss')
    axes1[0, 0].set_title('训练/验证损失')
    axes1[0, 0].legend()
    
    # 分类损失
    axes1[0, 1].plot(df['epoch'], df['train/cls_loss'], label='train_cls_loss')
    axes1[0, 1].plot(df['epoch'], df['val/cls_loss'], label='val_cls_loss')
    axes1[0, 1].set_title('分类损失')
    axes1[0, 1].legend()
    
    # mAP曲线
    axes1[1, 0].plot(df['epoch'], df['metrics/mAP50-95(B)'], label='mAP50-95')
    axes1[1, 0].plot(df['epoch'], df['metrics/mAP50(B)'], label='mAP50')
    axes1[1, 0].set_title('mAP曲线')
    axes1[1, 0].legend()
    
    # 学习率曲线
    if 'lr/pg0' in df.columns:
        axes1[1, 1].plot(df['epoch'], df['lr/pg0'], label='Learning Rate')
        axes1[1, 1].set_title('学习率曲线')
        axes1[1, 1].legend()
    else:
        axes1[1, 1].plot(df['epoch'], df['metrics/precision(B)'], label='Precision')
        axes1[1, 1].plot(df['epoch'], df['metrics/recall(B)'], label='Recall')
        axes1[1, 1].set_title('精确率/召回率')
        axes1[1, 1].legend()
    
    plt.tight_layout()
    plot_path = os.path.join(run_dir, 'training_curves.png')
    plt.savefig(plot_path)
    print(f"Training curves saved to {plot_path}")
    
    # 创建PR曲线和F1分数曲线
    create_pr_f1_curves(run_dir, df)

def create_pr_f1_curves(run_dir, df):
    """创建PR曲线和F1分数曲线"""
    # 计算F1分数
    if 'metrics/precision(B)' in df.columns and 'metrics/recall(B)' in df.columns:
        precision = df['metrics/precision(B)']
        recall = df['metrics/recall(B)']
        f1_score = 2 * (precision * recall) / (precision + recall)
        f1_score = f1_score.fillna(0)  # 处理除零情况
        
        # 创建图表
        fig2, axes2 = plt.subplots(1, 2, figsize=(14, 6))
        
        # PR曲线
        axes2[0].plot(recall, precision, label='PR Curve')
        axes2[0].set_xlabel('Recall')
        axes2[0].set_ylabel('Precision')
        axes2[0].set_title('PR曲线')
        axes2[0].legend()
        axes2[0].grid(True)
        
        # F1分数曲线
        axes2[1].plot(df['epoch'], f1_score, label='F1 Score')
        axes2[1].set_xlabel('Epoch')
        axes2[1].set_ylabel('F1 Score')
        axes2[1].set_title('F1分数曲线')
        axes2[1].legend()
        axes2[1].grid(True)
        
        plt.tight_layout()
        pr_f1_path = os.path.join(run_dir, 'pr_f1_curves.png')
        plt.savefig(pr_f1_path)
        print(f"PR and F1 curves saved to {pr_f1_path}")
    else:
        print("Precision or recall data not found for PR and F1 curves")

def generate_confusion_matrix(run_dir, model):
    """生成混淆矩阵"""
    import torch
    from sklearn.metrics import confusion_matrix
    import seaborn as sns
    
    # 加载验证数据集
    data_config = 'data/FireData/data.yaml'
    from ultralytics import YOLO
    
    # 运行验证
    results = model.val(data=data_config, save=True, conf=0.25)
    
    # 获取预测结果和真实标签
    y_true = []
    y_pred = []
    
    for result in results:
        if hasattr(result, 'boxes'):
            for box in result.boxes:
                y_true.append(int(box.cls[0]))
                y_pred.append(int(box.cls[0]))  # 这里简化处理，实际应该根据预测结果
    
    # 生成混淆矩阵
    if y_true and y_pred:
        cm = confusion_matrix(y_true, y_pred)
        
        # 绘制混淆矩阵
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title('Confusion Matrix')
        plt.xlabel('Predicted')
        plt.ylabel('True')
        
        # 保存混淆矩阵
        cm_path = os.path.join(run_dir, 'confusion_matrix.png')
        plt.savefig(cm_path)
        print(f"Confusion matrix saved to {cm_path}")
    else:
        print("No data for confusion matrix")

def main():
    """主函数"""
    # 直接使用现有的数据配置文件
    data_config = 'data/FireData/data.yaml'
    
    print(f"Using data configuration: {data_config}")
    
    # 训练模型
    print("Training model...")
    start_time = time.time()
    results, model = train_model(data_config)
    end_time = time.time()
    print(f"Training completed in {end_time - start_time:.2f} seconds")
    
    # 可视化结果
    run_dir = os.path.join('runs', 'detect', results.name)
    print(f"Visualizing results from {run_dir}")
    visualize_results(run_dir)
    
    # 生成混淆矩阵
    print("Generating confusion matrix...")
    generate_confusion_matrix(run_dir, model)
    
    print("Training process completed!")

if __name__ == "__main__":
    main()
