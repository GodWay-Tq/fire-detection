"""
安全文件工具模块
提供原子写入、数据校验等安全文件操作功能
"""

import os
import json
import tempfile
import shutil
from datetime import datetime


def atomic_json_write(file_path, data, encoding='utf-8'):
    """
    原子性JSON文件写入
    
    使用"临时文件→验证→原子重命名"的三步策略，
    确保即使程序崩溃也不会损坏原有数据
    
    Args:
        file_path: 目标文件路径
        data: 要写入的Python对象（dict/list）
        encoding: 文件编码，默认utf-8
        
    Returns:
        bool: 写入成功返回True，失败返回False
        
    Example:
        >>> data = [{"id": 1, "name": "test"}]
        >>> success = atomic_json_write("data.json", data)
        >>> print(success)
        True
    """
    try:
        # 确保目录存在
        dir_name = os.path.dirname(file_path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name)
        
        # 第1步：创建临时文件（在同一目录下，确保同一文件系统）
        dir_name = dir_name or '.'
        temp_fd, temp_path = tempfile.mkstemp(
            dir=dir_name,
            prefix='.tmp_',
            suffix='.json'
        )
        
        try:
            # 第2步：写入临时文件
            with os.fdopen(temp_fd, 'w', encoding=encoding) as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.flush()  # 强制刷新到磁盘
                os.fsync(f.fileno())  # 确保数据物理写入磁盘
            
            # 第3步：验证写入的数据可以正确读取
            with open(temp_path, 'r', encoding=encoding) as f:
                json.load(f)  # 验证JSON格式正确性
            
            # 第4步：原子重命名（在大多数操作系统上是原子操作）
            if os.path.exists(file_path):
                # Windows下需要先删除目标文件
                try:
                    os.replace(temp_path, file_path)
                except OSError:
                    # 某些系统可能不支持os.replace
                    shutil.move(temp_path, file_path)
            else:
                os.rename(temp_path, file_path)
            
            return True
            
        except Exception as e:
            # 如果任何步骤失败，清理临时文件
            if os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except:
                    pass
            raise e
            
    except Exception as e:
        print(f"[ERROR] 原子写入失败 {file_path}: {e}")
        return False


def safe_json_read(file_path, encoding='utf-8', backup_corrupted=True):
    """
    安全的JSON文件读取（带自动修复功能）
    
    Args:
        file_path: 文件路径
        encoding: 文件编码
        backup_corrupted: 是否自动备份损坏的文件
        
    Returns:
        tuple: (data, success, message)
               - data: 读取到的数据（失败时为[]）
               - success: 是否成功
               - message: 状态消息
    """
    if not os.path.exists(file_path):
        return [], False, "文件不存在"
    
    # 检查文件大小（空文件肯定是损坏的）
    file_size = os.path.getsize(file_path)
    if file_size == 0:
        if backup_corrupted:
            _backup_corrupted_file(file_path)
        return [], False, "文件为空（可能损坏）"
    
    # 尝试用指定编码读取
    try:
        with open(file_path, 'r', encoding=encoding) as f:
            data = json.load(f)
        
        # 验证数据结构
        if not isinstance(data, list):
            if backup_corrupted:
                _backup_corrupted_file(file_path)
            return [], False, "数据格式错误：期望列表"
        
        return data, True, f"成功加载 {len(data)} 条记录"
        
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        # 尝试其他编码
        for alt_encoding in ['gbk', 'latin-1']:
            try:
                with open(file_path, 'r', encoding=alt_encoding) as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return data, True, f"使用{alt_encoding}编码成功加载 {len(data)} 条记录"
            except:
                continue
        
        # 所有编码都失败，文件确实损坏
        if backup_corrupted:
            _backup_corrupted_file(file_path)
        return [], False, f"文件已损坏：{str(e)}"
        
    except Exception as e:
        return [], False, f"读取失败：{str(e)}"


def _backup_corrupted_file(file_path):
    """备份损坏的文件"""
    try:
        dir_name = os.path.dirname(file_path) or '.'
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = os.path.join(
            dir_name,
            f"detection_history_corrupted_{timestamp}.json"
        )
        
        # 重命名损坏的文件
        os.rename(file_path, backup_path)
        print(f"[INFO] 已备份损坏文件到: {backup_path}")
        
    except Exception as e:
        print(f"[WARNING] 备份损坏文件失败: {e}")


def validate_history_data(data):
    """
    校验历史记录数据的完整性
    
    Args:
        data: 历史记录列表
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not isinstance(data, list):
        return False, "数据必须是列表类型"
    
    for i, record in enumerate(data):
        if not isinstance(record, dict):
            return False, f"第{i+1}条记录不是字典类型"
        
        # 检查必需字段
        required_fields = ['id', 'timestamp', 'type']
        for field in required_fields:
            if field not in record:
                return False, f"第{i+1}条记录缺少必需字段: {field}"
    
    return True, "数据格式正确"