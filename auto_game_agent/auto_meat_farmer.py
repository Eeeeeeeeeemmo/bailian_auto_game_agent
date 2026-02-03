import os
import sys
import time
import keyboard
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入必要的模块
from game_agent import GameAgent
from mouse_controller import MouseController
from capture import ScreenCapture
from utils import Utils

class MeatFarmerTest:
    def __init__(self, teleport_coords=None):
        """
        Args:
            teleport_coords: 传送阵的相对坐标 (x, y)，使用配置文件中的坐标
        """
        # 创建游戏代理实例
        self.agent = GameAgent()

        # 创建Utils实例，传入已有的GameAgent实例
        self.utils = Utils(agent=self.agent)
        
        # 创建屏幕捕获器和鼠标控制器实例
        self.capturer = ScreenCapture()
        self.mouse = MouseController(move_duration=0.1)
        
        # 读取配置文件
        self.config = self.utils.load_config()
        
        # 检查配置
        self._check_config()
        
        # 获取传送阵坐标
        if teleport_coords:
            self.teleport_coords = teleport_coords
        else:
            # 使用配置文件中的传送阵坐标
            self.teleport_coords = tuple(self.config['ui_elements']['teleport_altar']['coords'])
        
        print("=== 传送阵功能测试初始化完成 ===")
        print(f"使用的传送阵相对坐标: {self.teleport_coords}")
    
    def _check_config(self):
        """
        检查配置是否完整
        """
        # 检查传送阵坐标
        if not self.config['ui_elements']['teleport_altar']['coords']:
            print("错误: 配置文件中缺少传送阵坐标")
            sys.exit(1)
        
        print("✓ 配置文件检查通过")
    
    def click_teleport(self):
        """
        点击传送阵
        """
        print("\n=== 点击传送阵 ===")
        
        # 将相对坐标转换为绝对坐标
        absolute_coords = self.utils.convert_relative_to_absolute(self.teleport_coords)
        absolute_x, absolute_y = absolute_coords
        
        # 使用绝对坐标点击传送阵
        print(f"点击传送阵 (相对坐标): {self.teleport_coords}")
        print(f"点击传送阵 (绝对坐标): ({absolute_x}, {absolute_y})")
        self.mouse.click(absolute_x, absolute_y)
        
        # 等待
        teleport_delay = self.config.get('timing', {}).get('open_map_delay', 0.5)
        print(f"等待 ({teleport_delay}秒)...")
        time.sleep(teleport_delay)
        
        print("✓ 传送阵点击完成")
    
    def select_endless_abyss_section(self):
        """
        选择无尽深渊板块
        """
        print("\n=== 选择无尽深渊板块 ===")
        
        # 从配置文件中获取无尽深渊板块坐标
        abyss_coords = tuple(self.config['game_map']['endless_abyss']['map_selection_coords'])
        
        # 将相对坐标转换为绝对坐标
        absolute_coords = self.utils.convert_relative_to_absolute(abyss_coords)
        absolute_x, absolute_y = absolute_coords
        
        # 点击无尽深渊板块
        print(f"点击无尽深渊板块 (相对坐标): {abyss_coords}")
        print(f"点击无尽深渊板块 (绝对坐标): ({absolute_x}, {absolute_y})")
        self.mouse.click(absolute_x, absolute_y)
        
        # 等待界面切换
        time.sleep(self.config.get('timing', {}).get('open_map_delay', 0.5))
        
        print("✓ 无尽深渊板块选择成功")
    
    def select_molten_realm_map(self):
        """
        选择熔火之境地图
        """
        print("\n=== 选择熔火之境地图 ===")
        
        # 从配置文件中获取熔火之境地图坐标
        molten_coords = tuple(self.config['game_map']['endless_abyss']['maps']['molten_realm']['map_selection_coords'])
        
        # 将相对坐标转换为绝对坐标
        absolute_coords = self.utils.convert_relative_to_absolute(molten_coords)
        absolute_x, absolute_y = absolute_coords
        
        # 点击熔火之境地图
        print(f"点击熔火之境地图 (相对坐标): {molten_coords}")
        print(f"点击熔火之境地图 (绝对坐标): ({absolute_x}, {absolute_y})")
        self.mouse.click(absolute_x, absolute_y)
        
        # 等待界面切换
        time.sleep(self.config.get('timing', {}).get('open_map_delay', 0.5))
        
        print("✓ 熔火之境地图选择成功")
    
    def select_war_god_tomb_teleport(self):
        """
        选择战神陵传送点
        """
        print("\n=== 选择战神陵传送点 ===")
        
        # 从配置文件中获取战神陵传送点坐标
        tomb_coords = tuple(self.config['game_map']['endless_abyss']['maps']['molten_realm']['teleport_points']['war_god_tomb']['coords'])
        
        # 将相对坐标转换为绝对坐标
        absolute_coords = self.utils.convert_relative_to_absolute(tomb_coords)
        absolute_x, absolute_y = absolute_coords
        
        # 点击战神陵传送点
        print(f"点击战神陵传送点 (相对坐标): {tomb_coords}")
        print(f"点击战神陵传送点 (绝对坐标): ({absolute_x}, {absolute_y})")
        self.mouse.click(absolute_x, absolute_y)
        
        # 等待传送确认
        time.sleep(self.config.get('timing', {}).get('travel_delay', 10.0))
        
        print("✓ 战神陵传送点选择成功")


    
    def auto_farm(self):
        """
        地图导航测试主函数 - 使用战神陵路线
        """
        print("=== 战神陵路线导航测试 ===")

        try:
            # 加载战神陵路线配置
            route_name = "war_god_tomb_route"
            print(f"\n加载路线配置: {route_name}")

            # 列出可用路线
            print("\n可用路线:")
            routes = self.agent.route_manager.list_routes()
            if not routes:
                print("  无可用路线，请检查routes_config.json配置文件")
                return

            for i, (name, config) in enumerate(routes, 1):
                print(f"  {i}. {name}: {config['description']}")

            # 检查战神陵路线是否存在
            if route_name not in self.agent.route_manager.routes:
                print(f"\n错误: 路线 '{route_name}' 不存在")
                print("请检查routes/routes_config.json文件中的路线配置")
                return

            # 步骤3：启动自动导航
            print(f"\n启动导航路线: {route_name}")
            print("导航控制:")
            print("  - 按空格键: 暂停/继续导航")
            print("  - 按ESC键: 退出程序")

            # 设置配置参数（根据需要调整）
            self.agent.set_config(
                move_interval=0.1,
                max_move_distance=150,
                use_goal_detection=False,
                navigate_move_duration=2.0  # 导航移动持续时间
            )

            # 激活路线并开始导航
            if self.agent.navigate_route(route_name):
                # 启动主循环
                self.agent.start()

                print("\n导航已启动！")
                print("角色将按照战神陵路线自动移动")
                
                try:
                    # 保持主线程运行，等待ESC键退出
                    while self.agent.running:
                        time.sleep(0.1)

                        # 检查退出键
                        if keyboard.is_pressed('esc'):
                            print("\n检测到ESC键，停止导航")
                            break
                finally:
                    self.agent.stop()
                    self.agent.stop_navigation()
            else:
                print("\n启动导航失败")
                return

            print("\n=== 测试完成 ===")
            print("导航已停止！")

        except KeyboardInterrupt:
            print("\n测试被用户中断")
            return False
        except Exception as e:
            print(f"\n测试发生错误: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        return True
        
    def run_test(self, loop_times=None):
        """
        运行刷肉测试
        
        Args:
            loop_times: 循环次数，如果为None则无限循环
        """
        print("\n=== 开始传送阵循环刷肉测试 ===")
        print("\n控制说明:")
        print("  - 按ESC键: 停止当前刷图并退出程序")
        print("  - 刷图过程中按空格键: 暂停/继续导航")
        
        try:
            # 1. 设置游戏区域
            self.agent.set_game_region()
            # 设置捕获器的区域
            self.capturer.region = self.agent.region_of_interest
            
            loop_count = 0
            
            while loop_times is None or loop_count < loop_times:
                loop_count += 1
                print(f"\n\n=== 第 {loop_count} 轮刷图开始 ===")
                
                try:
                    # 2. 点击传送阵
                    self.click_teleport()
                    
                    # 3. 选择无尽深渊板块
                    self.select_endless_abyss_section()
                    
                    # 4. 选择熔火之境地图
                    self.select_molten_realm_map()
                    
                    # 5. 选择战神陵传送点
                    self.select_war_god_tomb_teleport()

                    # 6. 开始自动刷怪
                    if self.auto_farm():
                        # 7. 回城
                        self.utils.back_home()
                        print(f"\n=== 第 {loop_count} 轮回城操作完成 ===")
                        
                        # 循环间的短暂延迟
                        if loop_times is None or loop_count < loop_times:
                            delay = self.config.get('timing', {}).get('loop_delay', 1.0)
                            print(f"\n等待 {delay} 秒后开始下一轮刷图...")
                            time.sleep(delay)
                            
                            # 检查是否按了ESC键
                            if keyboard.is_pressed('esc'):
                                print("\n检测到ESC键，停止循环刷图")
                                break
                except Exception as e:
                    print(f"\n第 {loop_count} 轮刷图发生错误: {e}")
                    import traceback
                    traceback.print_exc()
                    
                    # 检查是否按了ESC键
                    if keyboard.is_pressed('esc'):
                        print("\n检测到ESC键，停止循环刷图")
                        break
                    
                    # 发生错误后继续下一轮
                    continue
                
        except KeyboardInterrupt:
            print("\n测试被用户中断")
        except Exception as e:
            print(f"\n测试初始化发生错误: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print("\n\n=== 循环刷图测试结束 ===")

# 主函数
if __name__ == "__main__":
    # 使用配置文件中的传送阵坐标
    test = MeatFarmerTest()
    # 运行无限循环刷图
    test.run_test(loop_times=None)
