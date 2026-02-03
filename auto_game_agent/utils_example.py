import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入新创建的Utils类
from utils import Utils

def main():
    print("=== 使用Utils类示例 ===")
    
    try:
        # 创建Utils实例
        utils = Utils()
        
        # 示例2: 打开地图
        print("\n2. 打开地图")
        utils.open_map()
        
        # 示例3: 关闭地图
        print("\n3. 关闭地图")
        utils.close_map()
        
        print("\n=== Utils类示例执行完成 ===")
        
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()