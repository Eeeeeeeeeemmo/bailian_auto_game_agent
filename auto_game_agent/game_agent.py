import time
import threading
import keyboard
import random
import math
from capture import ScreenCapture
from mouse_controller import MouseController

from route_manager import RouteManager

class GameAgent:
    def __init__(self):
        """
        初始化游戏自动化代理
        """
        # 创建屏幕捕获器和鼠标控制器
        self.capturer = ScreenCapture()
        self.mouse = MouseController(move_duration=0.1)
        
        # 创建路线管理器
        self.route_manager = RouteManager()
        
        # 自动导航相关状态
        self.navigating = False  # 是否正在自动导航
        self.current_waypoint = None  # 当前目标路点
        self.waypoint_delay_timer = 0  # 路点延迟计时器
        
        # 日志相关
        self.last_log_time = time.time()  # 上次日志打印时间
        
        # 配置参数
        self.running = False
        self.paused = False
        self.region_of_interest = None  # 游戏区域
        self.move_interval = 0.5  # 移动间隔（秒）
        self.max_move_distance = 200  # 最大移动距离
        self.use_goal_detection = False  # 是否使用目标检测
        self.goal_color = (255, 0, 0)  # 目标颜色（BGR格式）
        self.tolerance = 30  # 颜色容差
        self.navigate_move_duration = 1.5  # 导航移动持续时间（秒）
        
        # 加载路线配置
        self.route_manager.load_config()
        
        # 键盘事件监听
        self.setup_keyboard_listeners()
        
        print("游戏自动化代理初始化完成")
        print("快捷键:")
        print("  - 空格键: 暂停/继续或停止导航")
        print("  - ESC键: 退出程序")
        print("  - F1键: 设置游戏区域")
        print("  - F2键: 开始自动运行")
        print("  - F3键: 开启/关闭调试窗口")
    
    def setup_keyboard_listeners(self):
        """
        设置键盘事件监听器
        """
        # 使用线程监听键盘事件，避免阻塞主循环
        keyboard_thread = threading.Thread(target=self._keyboard_listener_thread, daemon=True)
        keyboard_thread.start()
    
    def _keyboard_listener_thread(self):
        """
        键盘事件监听线程函数
        """
        try:
            while True:
                # 空格键：如果正在导航则停止导航，否则暂停/继续
                if keyboard.is_pressed('space'):
                    if self.navigating:
                        self.stop_navigation()
                        time.sleep(0.3)  # 防抖
                    else:
                        self.toggle_pause()
                        time.sleep(0.3)  # 防抖
                
                # ESC键：退出
                elif keyboard.is_pressed('esc'):
                    self.stop()
                    time.sleep(0.3)
                
                # F1键：设置游戏区域
                elif keyboard.is_pressed('f1'):
                    self.set_game_region()
                    time.sleep(0.3)
                
                # F2键：开始运行
                elif keyboard.is_pressed('f2'):
                    # 如果正在导航，先停止导航
                    if self.navigating:
                        self.stop_navigation()
                    
                    if not self.running:
                        self.start()
                    time.sleep(0.3)
                
                # F3键：开启/关闭调试窗口
                elif keyboard.is_pressed('f3'):
                    # 假设capturer有show_debug_window属性
                    if hasattr(self.capturer, 'show_debug_window'):
                        self.capturer.show_debug_window = not self.capturer.show_debug_window
                        status = "开启" if self.capturer.show_debug_window else "关闭"
                        print(f"调试窗口已{status}")
                    time.sleep(0.3)
                
                time.sleep(0.01)
        except Exception as e:
            print(f"键盘监听错误: {e}")
    
    def set_game_region(self):
        """
        设置游戏区域（ROI）
        让用户通过拖动鼠标来选择游戏区域，使用Tkinter显示明显的红色选择框
        """
        import win32api
        import win32con
        import threading
        import tkinter as tk
        
        print("请按住鼠标左键并拖动来选择游戏区域，松开鼠标完成选择...")
        
        # 记录区域坐标
        region_selected = [False]
        selected_region = [None]
        
        # 使用Tkinter创建一个全屏半透明窗口来显示红色选择框
        root = tk.Tk()
        root.attributes('-alpha', 0.3)  # 半透明效果
        root.attributes('-fullscreen', True)  # 全屏显示
        root.attributes('-topmost', True)  # 窗口置顶
        root.configure(bg='white')  # 使用白色背景，半透明效果下不会明显
        
        # 创建画布用于绘制红色选择框
        canvas = tk.Canvas(root, bg='white', highlightthickness=0)  # 使用白色背景以避免颜色名称错误
        canvas.pack(fill=tk.BOTH, expand=True)
        
        # 记录选择状态
        selecting = [False]
        start_x = [0]
        start_y = [0]
        rect_id = [None]
        
        # 鼠标按下事件
        def on_mouse_down(event):
            selecting[0] = True
            start_x[0] = event.x
            start_y[0] = event.y
            print(f"开始选择: ({event.x}, {event.y})")
        
        # 鼠标移动事件
        def on_mouse_move(event):
            if selecting[0]:
                # 计算选择区域
                x = min(start_x[0], event.x)
                y = min(start_y[0], event.y)
                width = abs(event.x - start_x[0])
                height = abs(event.y - start_y[0])
                
                # 删除之前的矩形
                if rect_id[0]:
                    canvas.delete(rect_id[0])
                
                # 绘制新的红色矩形（粗边框，半透明填充）
                if width > 10 and height > 10:
                    rect_id[0] = canvas.create_rectangle(x, y, x + width, y + height, 
                                                        outline='red', width=4, fill='red', stipple='gray12')
                    print(f"当前选择区域: ({x}, {y}, {width}, {height})", end='\r')
        
        # 鼠标释放事件
        def on_mouse_up(event):
            if selecting[0]:
                selecting[0] = False
                
                # 计算选择区域
                x = min(start_x[0], event.x)
                y = min(start_y[0], event.y)
                width = abs(event.x - start_x[0])
                height = abs(event.y - start_y[0])
                
                print(f"\n结束选择: ({event.x}, {event.y})")
                
                # 验证区域有效性
                if width > 50 and height > 50:  # 要求最小区域大小
                    selected_region[0] = (x, y, width, height)
                    region_selected[0] = True
                    print("选择完成")
                else:
                    print("选择的区域太小，请重新选择一个更大的区域")
                
                # 关闭Tkinter窗口
                root.after(100, root.destroy)
        
        # 绑定鼠标事件
        canvas.bind('<Button-1>', on_mouse_down)
        canvas.bind('<Motion>', on_mouse_move)
        canvas.bind('<ButtonRelease-1>', on_mouse_up)
        
        # 按ESC键关闭窗口
        def on_esc(event):
            root.destroy()
        root.bind('<Escape>', on_esc)
        
        # 启动Tkinter主循环
        root.mainloop()
        
        # 如果成功选择了区域，更新配置
        if region_selected[0] and selected_region[0]:
            self.region_of_interest = selected_region[0]
            self.capturer = ScreenCapture(region=self.region_of_interest)
            print(f"游戏区域设置成功: {self.region_of_interest}")
        else:
            print("区域选择失败、取消或无效，请重新设置")
    
    def toggle_pause(self):
        """
        切换暂停状态
        """
        self.paused = not self.paused
        if self.paused:
            print("程序已暂停")
        else:
            print("程序继续运行")
    
    def start(self):
        """
        开始自动运行
        """
        if not self.running:
            self.running = True
            self.paused = False
            print("开始自动运行")
            
            # 创建并启动主循环线程
            self.main_thread = threading.Thread(target=self.main_loop, daemon=True)
            self.main_thread.start()
    
    def stop(self):
        """
        停止自动运行
        """
        self.running = False
        self.paused = False
        print("程序已停止")
    
    def find_move_target(self):
        """
        寻找移动目标
        返回: (x, y) 坐标，如果没有找到则返回None
        """
        if self.use_goal_detection and self.region_of_interest:
            # 使用颜色检测寻找目标
            targets = self.capturer.find_color(self.goal_color, self.tolerance)
            if targets:
                # 返回第一个找到的目标
                return targets[0]
        
        # 如果没有目标检测或未找到目标，返回随机位置
        if self.region_of_interest:
            # 在游戏区域内随机移动
            x = self.region_of_interest[0] + random.randint(50, self.region_of_interest[2] - 50)
            y = self.region_of_interest[1] + random.randint(50, self.region_of_interest[3] - 50)
        else:
            # 在整个屏幕上随机移动
            x = random.randint(50, 1800)
            y = random.randint(50, 900)
        
        return (x, y)
    
    def move_to_random_position(self):
        """
        移动到随机位置，使用托盘移动方式
        """
        try:
            # 获取游戏区域尺寸和位置
            game_x, game_y, game_width, game_height = self.region_of_interest
            
            # 检查游戏区域是否有效
            if game_width > 0 and game_height > 0:
                # 随机选择移动方向（-π/4 到 π/4之间，偏向水平移动）
                direction = random.uniform(-math.pi/4, math.pi/4)
                
                # 使用托盘移动方式移动角色，传递游戏区域的位置坐标
                print(f"尝试移动角色到随机位置，方向: {direction:.2f}弧度")
                success = self.mouse.move_character_with_tray(
                    game_x, game_y, game_width, game_height, 
                    direction=direction,
                    move_distance_percent=0.1,
                    hold_time=2.0
                )
                
                print(f"角色移动{'成功' if success else '失败'}")
                return success
            else:
                print("无效的游戏区域尺寸")
                return False
        except Exception as e:
            print(f"移动角色时发生错误: {e}")
            return False
    
    def navigate_route(self, route_name):
        """
        开始导航指定路线
        参数:
            route_name: 路线名称
        返回:
            是否成功开始导航
        """
        # 激活路线
        if not self.route_manager.activate_route(route_name):
            print(f"无法激活路线: {route_name}")
            return False
        
        # 设置导航状态
        self.navigating = True
        self.current_waypoint = self.route_manager.get_current_waypoint()
        
        # 重置计时器
        self.waypoint_delay_timer = 0
        
        print(f"开始导航路线: {route_name}")
        if self.current_waypoint:
            print(f"当前目标路点: {self.current_waypoint['turn_point_name']}")
        
        return True
    
    def stop_navigation(self):
        """
        停止当前导航
        """
        self.navigating = False
        self.running = False  # 导航结束时也停止运行状态，确保主循环退出
        self.current_waypoint = None
        self.turn_detected = False
        print("导航已停止")
    

    
    def process_waypoint(self):
        """
        处理当前路点的导航逻辑
        返回:
            是否需要移动
        """
        # 检查是否有路点
        if not self.current_waypoint:
            print("当前没有路点，导航结束")
            self.stop_navigation()
            return False
        
        # 获取路点信息
        waypoint = self.current_waypoint
        turn_point_name = waypoint["turn_point_name"]
        move_direction = waypoint.get("move_direction")
        delay = waypoint.get("delay", 0)  # 获取延迟时间，默认0秒
        
        # 每1秒打印一次路点信息
        current_time = time.time()
        if current_time - self.last_log_time >= 1:
            print(f"当前路点: {turn_point_name}, 移动方向: {move_direction}, 延迟: {delay}秒")
            self.last_log_time = current_time
        
        # 检查是否正在执行延迟
        if delay > 0 and self.waypoint_delay_timer > 0:
            # 计算已经过去的时间
            elapsed = time.time() - self.waypoint_delay_timer
            remaining = delay - elapsed
            
            if remaining > 0:
                # 延迟还没有结束
                # 每1秒打印一次延迟信息
                current_time = time.time()
                if current_time - self.last_log_time >= 1:
                    print(f"路点延迟中，剩余 {remaining:.1f} 秒")
                    self.last_log_time = current_time
                return False
            else:
                # 延迟结束，准备移动到下一个路点
                print(f"路点 {turn_point_name} 延迟结束")
                self.waypoint_delay_timer = 0  # 重置延迟计时器
                # 移动到下一个路点
                self.route_manager.move_to_next_waypoint()
                self.current_waypoint = self.route_manager.get_current_waypoint()
                return False
        
        # 没有延迟或延迟已完成，需要移动到当前路点
        return True
        
        if self.current_waypoint:
            print(f"开始导航到下一个路点: {self.current_waypoint['turn_point_name']}")
            self.last_log_time = time.time()  # 更新日志时间
            # 有下一个路点，需要移动到新的路点
            return True
        else:
            print("导航路线已完成")
            self.stop_navigation()
            # 没有下一个路点，不需要移动
            return False
    
    def navigate_step(self):
        """
        执行导航步骤
        返回:
            是否成功执行导航步骤
        """
        # 检查是否正在导航
        if not self.navigating:
            return False
        
        # 检查游戏区域
        if not self.region_of_interest:
            print("游戏区域未设置，无法导航")
            return False
        
        # 处理路点
        should_move = self.process_waypoint()
        
        # 如果需要移动
        if should_move:
            try:
                # 获取游戏区域尺寸和位置
                game_x, game_y, game_width, game_height = self.region_of_interest
                
                # 确定移动方向
                direction = None
                if self.current_waypoint and self.current_waypoint.get("move_direction") is not None:
                    direction = self.current_waypoint["move_direction"]
                else:
                    # 没有有效的移动方向，不移动
                    print("没有有效的移动方向，跳过移动")
                    return False
                
                # 使用路点配置的移动时间
                move_time = self.navigate_move_duration  # 默认值
                if self.current_waypoint and self.current_waypoint.get("move_time") is not None:
                    move_time = self.current_waypoint["move_time"]
                
                print(f"导航移动，方向: {direction:.2f}弧度，持续时间: {move_time}秒")
                success = self.mouse.move_character_with_tray(
                    game_x, game_y, game_width, game_height, 
                    direction=direction,
                    move_distance_percent=0.1,
                    hold_time=move_time,
                    return_to_center=False  # 连续导航时不返回托盘中心，避免逆行动作
                )
                
                print(f"导航移动{'成功' if success else '失败'}")
                
                # 移动完成后，检查当前路点是否需要延迟
                if success and self.current_waypoint and self.current_waypoint.get("delay", 0) > 0:
                    print(f"移动完成，开始路点 {self.current_waypoint['turn_point_name']} 的延迟 {self.current_waypoint['delay']} 秒")
                    self.waypoint_delay_timer = time.time()
                    self.last_log_time = time.time()  # 更新日志时间
                
                return success
                
            except Exception as e:
                print(f"导航移动时发生错误: {e}")
                return False
        
        return True
    
    def main_loop(self):
        """
        主循环函数
        实现移动2秒后暂停0.5秒的循环模式，支持导航功能
        """
        print("主循环已启动")
        
        while self.running:
            if not self.paused:
                try:
                    # 如果正在导航，执行导航步骤
                    if self.navigating:
                        self.navigate_step()
                        # 导航时使用较短的间隔
                        time.sleep(0.5)
                    # 不再执行随机移动
                    else:
                        # 非导航状态下暂停以降低CPU使用率
                        time.sleep(1)
                except Exception as e:
                    print(f"主循环错误: {e}")
                    time.sleep(1)  # 发生错误时暂停一下
            else:
                # 暂停状态下降低CPU使用率
                time.sleep(0.1)
        
        print("主循环已停止")
    
    def start_route_navigation(self, route_name):
        """
        启动路线导航（公开方法）
        参数:
            route_name: 路线名称
        """
        # 确保导航时不处于暂停状态
        self.paused = False
        
        # 开始导航
        return self.navigate_route(route_name)
    
    def set_config(self, **kwargs):
        """
        设置配置参数
        参数:
            move_interval: 移动间隔（秒）
            max_move_distance: 最大移动距离
            use_goal_detection: 是否使用目标检测
            goal_color: 目标颜色（BGR格式）
            tolerance: 颜色容差
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
                print(f"配置更新: {key} = {value}")

# 主程序入口
if __name__ == "__main__":
    try:
        # 创建游戏代理实例
        agent = GameAgent()
        
        # 可以在这里设置一些自定义配置
        agent.set_config(
            move_interval=0.3,
            max_move_distance=150,
            use_goal_detection=False
        )
        
        print("请按F1键设置游戏区域，然后按F2键开始自动运行")
        
        # 保持主程序运行
        while agent.running or not agent.running:  # 等待用户退出
            time.sleep(1)
            
            # 检查是否按下了ESC键
            if keyboard.is_pressed('esc'):
                agent.stop()
                break
                
    except KeyboardInterrupt:
        print("程序被用户中断")
    except Exception as e:
        print(f"程序错误: {e}")
    finally:
        print("程序已退出")