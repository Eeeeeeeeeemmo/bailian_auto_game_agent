import os
import sys
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入必要的类和模块
from game_agent import GameAgent
from utils import Utils

def test_map_coordinates_recognition():
    print("=== 地图坐标识别测试 ===")
    
    try:
        # 创建GameAgent实例
        agent = GameAgent()
        
        # 步骤1: 设置游戏区域
        print("\n1. 设置游戏区域")
        agent.set_game_region()
        
        # 创建Utils实例，传入GameAgent
        utils = Utils(agent=agent)
        
        # 步骤2: 打开地图 - 已注释，仅测试文字识别功能
        # print("\n2. 打开地图")
        # utils.open_map()

        
        # 等待地图完全加载
        map_coords_delay = utils.config.get('timing', {}).get('map_coords_delay', 1.0)
        print(f"等待坐标显示 ({map_coords_delay}秒)...")
        time.sleep(map_coords_delay)
        
        # 步骤4: 识别坐标
        print("\n3. 识别地图坐标")
        
        # 可以根据需要调整ROI（感兴趣区域）
        # 默认使用整个地图区域，或者可以在配置文件中设置
        coords_roi = None
        
        # 从配置文件读取坐标识别区域（如果有）
        if 'coordinates_recognition' in utils.config:
            coords_config = utils.config['coordinates_recognition']
            if 'roi' in coords_config:
                coords_roi = tuple(coords_config['roi'])
                print(f"使用配置的坐标识别区域: {coords_roi}")
        
        # 尝试识别坐标
        map_coordinates = utils.capturer.recognize_coordinates(coords_roi)
        
        if map_coordinates:
            print(f"\n✓ 成功识别到队伍坐标: {map_coordinates}")
            print(f"  - X坐标: {map_coordinates[0]}")
            print(f"  - Y坐标: {map_coordinates[1]}")
        else:
            print("\n✗ 未能识别到队伍坐标")
            print("  请尝试以下解决方案:")
            print("  1. 确保地图上显示了队伍坐标")
            print("  2. 检查坐标识别区域(ROI)是否设置正确")
            print("  3. 调整文字识别的预处理参数")
        
        
        # 步骤5: 关闭地图 - 已注释，仅测试文字识别功能
        # print("\n5. 关闭地图")
        # utils.close_map()
        
        print("\n=== 地图坐标识别测试完成 ===")
        return map_coordinates
        
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        print("\n测试结束")

if __name__ == "__main__":
    test_map_coordinates_recognition()