"""
测试安全文件写入功能
验证原子写入机制是否正常工作
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ui.safe_file_utils import atomic_json_write, safe_json_read, validate_history_data


def test_atomic_write():
    """测试原子写入功能"""
    print("=" * 60)
    print("测试1: 原子写入基本功能")
    print("=" * 60)
    
    test_file = "logs/test_atomic_write.json"
    test_data = [
        {
            "id": 1,
            "timestamp": "2026-04-27 23:00:00",
            "type": "测试",
            "source": "test_data",
            "model": "best.pt",
            "target_count": 5,
            "class_distribution": {"Fire": 3, "Smoke": 2},
            "results": []
        }
    ]
    
    # 测试写入
    success = atomic_json_write(test_file, test_data)
    print(f"[OK] 写入结果: {'成功' if success else '失败'}")
    
    # 测试读取
    data, read_success, message = safe_json_read(test_file)
    print(f"[OK] 读取结果: {message}")
    print(f"[OK] 数据条数: {len(data)}")
    
    # 验证数据完整性
    is_valid, error_msg = validate_history_data(data)
    print(f"[OK] 数据校验: {'通过' if is_valid else f'失败 - {error_msg}'}")
    
    # 清理测试文件
    if os.path.exists(test_file):
        os.remove(test_file)
        print("[OK] 已清理测试文件")
    
    return success and read_success and is_valid


def test_empty_file_handling():
    """测试空文件处理"""
    print("\n" + "=" * 60)
    print("测试2: 空文件/损坏文件处理")
    print("=" * 60)
    
    test_file = "logs/test_corrupted.json"
    
    # 创建空文件（模拟损坏）
    with open(test_file, 'w') as f:
        pass  # 创建空文件
    
    # 尝试读取
    data, success, message = safe_json_read(test_file)
    print(f"[OK] 空文件处理: {message}")
    print(f"[OK] 返回数据: {data}")
    
    # 检查是否自动备份
    backup_files = [f for f in os.listdir("logs") if f.startswith("detection_history_corrupted_")]
    if backup_files:
        print(f"[OK] 已自动备份损坏文件: {backup_files[-1]}")
    else:
        print("[WARN] 未找到自动备份文件（可能已被清理）")
    
    return not success  # 应该返回失败


def test_append_operation():
    """测试追加操作（模拟真实场景）"""
    print("\n" + "=" * 60)
    print("测试3: 追加操作（模拟多次检测保存）")
    print("=" * 60)
    
    test_file = "logs/test_append.json"
    
    # 第一次写入
    data1 = [{"id": 1, "type": "视频", "target_count": 10}]
    success1 = atomic_json_write(test_file, data1)
    print(f"[OK] 第1次写入: {'成功' if success1 else '失败'}")
    
    # 读取并追加
    data, _, _ = safe_json_read(test_file)
    data.append({"id": 2, "type": "图片", "target_count": 5})
    success2 = atomic_json_write(test_file, data)
    print(f"[OK] 第2次追加: {'成功' if success2 else '失败'}")
    
    # 验证最终数据
    final_data, _, message = safe_json_read(test_file)
    print(f"[OK] 最终数据: {message}")
    print(f"[OK] 总记录数: {len(final_data)}")
    
    # 清理
    if os.path.exists(test_file):
        os.remove(test_file)
    
    return success1 and success2 and len(final_data) == 2


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("安全文件写入功能测试套件")
    print("=" * 60 + "\n")
    
    # 确保logs目录存在
    if not os.path.exists("logs"):
        os.makedirs("logs")
    
    results = []
    
    # 运行测试
    try:
        results.append(("原子写入基本功能", test_atomic_write()))
        results.append(("空文件处理", test_empty_file_handling()))
        results.append(("追加操作", test_append_operation()))
    except Exception as e:
        print(f"\n[ERROR] 测试过程中发生异常: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 输出总结
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + ("=" * 60))
    print("[SUCCESS] 所有测试通过！" if all_passed else "[WARNING] 部分测试失败")
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)