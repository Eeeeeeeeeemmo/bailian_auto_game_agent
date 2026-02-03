import os
import time
import keyboard
from game_agent import GameAgent
from mouse_controller import MouseController

class CoordinateRecorder:
    def __init__(self):
        """
        初始化坐标记录器
        """
        # 创建游戏代理实例
        self.agent = GameAgent()
        
        # 创建鼠标控制器实例
        self.mouse = MouseController(move_duration=0.1)
        
        # 记录的坐标列表
        self.coordinates = []
        
        # 输出文件路径
        self.output_file = "coordinates_output.txt"
        
        print("=== 坐标记录器初始化完成 ===")
        print("使用说明:")
        print("  1. 首先设置游戏区域")
        print("  2. 进入游戏后，将鼠标移动到需要记录的位置")
        print("  3. 按下空格键记录相对坐标")
        print("  4. 按ESC键退出程序")
    
    def setup_game_region(self):
        """
        设置游戏区域
        """
        print("\n=== 设置游戏区域 ===")
        
        # 调用GameAgent的方法设置游戏区域
        self.agent.set_game_region()
        
        # 等待区域设置完成
        while not self.agent.region_of_interest:
            time.sleep(0.1)
            
            # 按ESC键退出
            if keyboard.is_pressed('esc'):
                print("\n程序已退出")
                exit(0)
    
    def record_coordinate(self):
        """
        记录当前鼠标位置的相对坐标
        """
        # 获取当前鼠标位置
        current_pos = self.mouse.get_current_position()
        
        # 计算相对游戏区域的坐标
        region_x, region_y, _, _ = self.agent.region_of_interest
        relative_x = current_pos[0] - region_x
        relative_y = current_pos[1] - region_y
        
        # 记录坐标
        relative_coord = [relative_x, relative_y]
        self.coordinates.append(relative_coord)
        
        # 打印记录的坐标
        print(f"\n✓ 坐标记录成功: {relative_coord} (相对于游戏区域)")
        print(f"  全局坐标: {current_pos}")
        
        # 保存到文件
        self.save_to_file(relative_coord)
    
    def save_to_file(self, coordinate):
        """
        将坐标保存到输出文件
        """
        with open(self.output_file, 'a', encoding='utf-8') as f:
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] 相对坐标: {coordinate}\n")
        
        print(f"✓ 坐标已保存到文件: {self.output_file}")
    
    def start_recording(self):
        """
        开始记录坐标
        """
        print("\n=== 开始记录坐标 ===")
        print("将鼠标移动到需要记录的位置，按下空格键记录坐标，按ESC键退出")
        
        # 记录空格键的状态，用于检测按键变化
        space_pressed = False
        
        while True:
            time.sleep(0.01)
            
            # 检查ESC键退出
            if keyboard.is_pressed('esc'):
                print("\n程序已退出")
                break
            
            # 检测空格键状态变化（按下时记录坐标）
            current_space = keyboard.is_pressed('space')
            if current_space and not space_pressed:
                self.record_coordinate()
            
            space_pressed = current_space

# 主函数
if __name__ == "__main__":
    try:
        recorder = CoordinateRecorder()
        
        # 设置游戏区域
        recorder.setup_game_region()
        
        # 开始记录坐标
        recorder.start_recording()
        
        # 打印总结信息
        print("\n=== 记录总结 ===")
        print(f"总共记录了 {len(recorder.coordinates)} 个坐标")
        print(f"所有坐标已保存到: {recorder.output_file}")
        
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"\n程序错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n程序已退出")
