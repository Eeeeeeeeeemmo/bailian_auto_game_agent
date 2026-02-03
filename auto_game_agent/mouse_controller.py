import win32api
import win32con
import time
import random
import math
import json
import os

class MouseController:
    def __init__(self, move_duration=0.1, click_duration=0.05):
        """
        初始化鼠标控制器
        move_duration: 鼠标移动持续时间（秒）
        click_duration: 点击持续时间（秒）
        """
        self.move_duration = move_duration
        self.click_duration = click_duration
        # 鼠标控制安全设置
        self.safety_check = True
        self.screen_width = win32api.GetSystemMetrics(0)
        self.screen_height = win32api.GetSystemMetrics(1)
        
        # 加载配置文件
        self.config = self._load_config()
    
    def move_to(self, x, y, duration=None):
        """
        移动鼠标到指定位置
        x, y: 目标坐标
        duration: 移动持续时间，如果为None则使用默认值
        """
        try:
            # 安全检查
            if self.safety_check:
                if x < 0 or x >= self.screen_width or y < 0 or y >= self.screen_height:
                    print(f"目标坐标超出屏幕范围: ({x}, {y})")
                    return False
            
            if duration is None:
                duration = self.move_duration
            
            # 获取当前位置
            current_x, current_y = self.get_current_position()
            
            # 计算移动步长
            steps = int(duration * 100)  # 假设每秒100步
            if steps < 1:
                steps = 1
            
            dx = (x - current_x) / steps
            dy = (y - current_y) / steps
            
            # 逐步移动
            for i in range(steps):
                next_x = current_x + dx * (i + 1)
                next_y = current_y + dy * (i + 1)
                win32api.SetCursorPos((int(next_x), int(next_y)))
                time.sleep(duration / steps)
            
            return True
        except Exception as e:
            print(f"鼠标移动错误: {e}")
            return False
    
    def drag_to(self, x, y, duration=None, button='left'):
        """
        拖动鼠标到指定位置
        x, y: 目标坐标
        duration: 拖动持续时间
        button: 鼠标按钮
        """
        try:
            # 安全检查
            if self.safety_check:
                if x < 0 or x >= self.screen_width or y < 0 or y >= self.screen_height:
                    print(f"目标坐标超出屏幕范围: ({x}, {y})")
                    return False
            
            if duration is None:
                duration = self.move_duration
            
            # 按下鼠标按钮
            if button == 'left':
                button_code = win32con.MOUSEEVENTF_LEFTDOWN
            elif button == 'right':
                button_code = win32con.MOUSEEVENTF_RIGHTDOWN
            else:
                print(f"不支持的按钮类型: {button}")
                return False
            
            win32api.mouse_event(button_code, 0, 0, 0, 0)
            
            # 移动鼠标
            self.move_to(x, y, duration)
            
            # 释放鼠标按钮
            if button == 'left':
                button_code = win32con.MOUSEEVENTF_LEFTUP
            elif button == 'right':
                button_code = win32con.MOUSEEVENTF_RIGHTUP
            
            win32api.mouse_event(button_code, 0, 0, 0, 0)
            
            return True
        except Exception as e:
            print(f"鼠标拖动错误: {e}")
            return False
    
    def click(self, x=None, y=None, button='left', clicks=1, interval=0.0):
        """
        点击鼠标
        x, y: 点击位置，如果为None则点击当前位置
        button: 鼠标按钮
        clicks: 点击次数
        interval: 多次点击之间的间隔
        """
        try:
            # 如果指定了位置，先移动到该位置
            if x is not None and y is not None:
                if not self.move_to(x, y):
                    return False
            
            # 确定按钮代码
            if button == 'left':
                down_code = win32con.MOUSEEVENTF_LEFTDOWN
                up_code = win32con.MOUSEEVENTF_LEFTUP
            elif button == 'right':
                down_code = win32con.MOUSEEVENTF_RIGHTDOWN
                up_code = win32con.MOUSEEVENTF_RIGHTUP
            else:
                print(f"不支持的按钮类型: {button}")
                return False
            
            # 执行点击
            for i in range(clicks):
                win32api.mouse_event(down_code, 0, 0, 0, 0)
                time.sleep(self.click_duration)
                win32api.mouse_event(up_code, 0, 0, 0, 0)
                if i < clicks - 1:
                    time.sleep(interval)
            
            return True
        except Exception as e:
            print(f"鼠标点击错误: {e}")
            return False
    
    def press(self, x=None, y=None, button='left'):
        """
        按下鼠标按钮
        """
        try:
            if x is not None and y is not None:
                if not self.move_to(x, y):
                    return False
            
            if button == 'left':
                button_code = win32con.MOUSEEVENTF_LEFTDOWN
            elif button == 'right':
                button_code = win32con.MOUSEEVENTF_RIGHTDOWN
            else:
                print(f"不支持的按钮类型: {button}")
                return False
            
            win32api.mouse_event(button_code, 0, 0, 0, 0)
            return True
        except Exception as e:
            print(f"鼠标按下错误: {e}")
            return False
    
    def release(self, button='left'):
        """
        释放鼠标按钮
        """
        try:
            if button == 'left':
                button_code = win32con.MOUSEEVENTF_LEFTUP
            elif button == 'right':
                button_code = win32con.MOUSEEVENTF_RIGHTUP
            else:
                print(f"不支持的按钮类型: {button}")
                return False
            
            win32api.mouse_event(button_code, 0, 0, 0, 0)
            return True
        except Exception as e:
            print(f"鼠标释放错误: {e}")
            return False
    
    def move_circle(self, center_x, center_y, radius, steps=20, clockwise=True):
        """
        鼠标绕圆圈移动
        center_x, center_y: 圆心坐标
        radius: 半径
        steps: 步数
        clockwise: 是否顺时针
        """
        try:
            for i in range(steps):
                angle = 2 * math.pi * i / steps
                if not clockwise:
                    angle = -angle
                x = center_x + radius * math.cos(angle)
                y = center_y + radius * math.sin(angle)
                self.move_to(x, y, duration=self.move_duration / steps)
            return True
        except Exception as e:
            print(f"圆形移动错误: {e}")
            return False
    
    def move_with_jitter(self, x, y, jitter_amount=5, duration=None):
        """
        带抖动的移动（模仿人类操作）
        x, y: 目标坐标
        jitter_amount: 抖动幅度
        duration: 移动持续时间
        """
        try:
            if duration is None:
                duration = self.move_duration
            
            # 先移动到目标附近
            jitter_x = x + random.randint(-jitter_amount, jitter_amount)
            jitter_y = y + random.randint(-jitter_amount, jitter_amount)
            self.move_to(jitter_x, jitter_y, duration=duration * 0.7)
            
            # 再精确移动到目标位置
            self.move_to(x, y, duration=duration * 0.3)
            return True
        except Exception as e:
            print(f"抖动移动错误: {e}")
            return False
    
    def move_character(self, target_x, target_y, use_jitter=True):
        """
        移动游戏中的人物
        target_x, target_y: 目标位置
        use_jitter: 是否使用抖动模仿人类操作
        """
        try:
            if use_jitter:
                # 使用带抖动的移动
                return self.move_with_jitter(target_x, target_y)
            else:
                # 直接移动
                return self.move_to(target_x, target_y)
        except Exception as e:
            print(f"人物移动错误: {e}")
            return False
    
    def _load_config(self):
        """
        加载游戏配置文件
        """
        config_path = "game_config.json"
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            return config
        else:
            print(f"警告: 配置文件不存在: {config_path}")
            return {}
    
    def _move_to_tray_center(self, tray_center_x, tray_center_y, max_distance, add_jitter=False, duration=0.1):
        """
        辅助函数：移动鼠标到托盘中心
        参数:
            tray_center_x, tray_center_y: 托盘中心坐标
            max_distance: 距离阈值，超过则移动
            add_jitter: 是否添加随机抖动
            duration: 移动持续时间
        返回:
            是否成功
        """
        current_x, current_y = self.get_current_position()
        if math.hypot(current_x - tray_center_x, current_y - tray_center_y) > max_distance:
            target_x = tray_center_x + random.randint(-5, 5) if add_jitter else tray_center_x
            target_y = tray_center_y + random.randint(-5, 5) if add_jitter else tray_center_y
            return self.move_to(target_x, target_y, duration=duration)
        return True
    
    def move_character_with_tray(self, game_x, game_y, game_width, game_height, direction=None, move_distance_percent=0.1, hold_time=2.0, return_to_center=True):
        """
        通过按住托盘向周围移动角色
        参数:
            game_x: 游戏区域左上角X坐标
            game_y: 游戏区域左上角Y坐标
            game_width: 游戏区域宽度
            game_height: 游戏区域高度
            direction: 移动方向（弧度），None则随机方向
            move_distance_percent: 移动距离占宽度的百分比
            hold_time: 按住时间（秒）
            return_to_center: 移动完成后是否返回托盘中心（连续导航时设为False）
        返回:
            是否成功
        """
        try:
            # 获取托盘中心坐标
            if self.config and 'ui_elements' in self.config and 'move_tray_center' in self.config['ui_elements']:
                # 从配置文件读取相对坐标并转换为绝对坐标
                coords = self.config['ui_elements']['move_tray_center']['coords']
                tray_center_x = game_x + coords[0]
                tray_center_y = game_y + coords[1]
            else:
                # 默认计算：游戏区域下半中心
                tray_center_x = game_x + game_width // 2
                tray_center_y = game_y + int(game_height * 0.75)
            
            # 计算移动参数
            move_distance = int(game_width * move_distance_percent)
            direction = direction or random.uniform(0, 2 * math.pi)
            
            # 计算拖拽终点位置
            drag_x = int(tray_center_x + move_distance * math.cos(direction))
            drag_y = int(tray_center_y - move_distance * math.sin(direction))  # Y轴向下为正
            
            print(f"开始托盘移动 - 圆心: ({tray_center_x}, {tray_center_y}), 终点: ({drag_x}, {drag_y}), 方向: {direction:.2f}弧度")
            
            # 移动鼠标到托盘中心（如果需要）
            if not self._move_to_tray_center(tray_center_x, tray_center_y, max_distance=10, add_jitter=False, duration=0.1):
                return False
            
            # 确保鼠标已释放并执行拖拽
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(0.03)
            
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
            time.sleep(0.05)
            
            if not self.move_to(drag_x, drag_y, duration=0.2):
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                return False
            
            # 保持按住状态并释放
            time.sleep(hold_time)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            time.sleep(0.05)
            
            # 返回托盘中心（如果需要）
            if return_to_center:
                self._move_to_tray_center(tray_center_x, tray_center_y, max_distance=15, add_jitter=True, duration=0.1)
            
            print("托盘移动完成")
            return True
        except Exception as e:
            print(f"托盘移动错误: {e}")
            try:
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            except:
                pass
            return False
    
    def get_current_position(self):
        """
        获取鼠标当前位置
        返回: (x, y) 坐标
        """
        try:
            return win32api.GetCursorPos()
        except Exception as e:
            print(f"获取鼠标位置错误: {e}")
            return (0, 0)

# 示例用法
if __name__ == "__main__":
    controller = MouseController(move_duration=0.5)
    
    # 演示鼠标控制功能
    time.sleep(2)  # 给用户时间准备
    
    screen_width = win32api.GetSystemMetrics(0)
    screen_height = win32api.GetSystemMetrics(1)
    
    print(f"屏幕尺寸: {screen_width}x{screen_height}")
    print("5秒后开始演示鼠标控制...")
    time.sleep(5)
    
    # 演示移动到屏幕中心
    center_x, center_y = screen_width // 2, screen_height // 2
    print(f"移动到屏幕中心: ({center_x}, {center_y})")
    controller.move_to(center_x, center_y)
    time.sleep(1)
    
    # 演示圆形移动
    print("演示圆形移动...")
    controller.move_circle(center_x, center_y, 100)
    time.sleep(1)
    
    # 演示带抖动的移动
    print("演示带抖动的移动...")
    target_x, target_y = center_x + 200, center_y
    controller.move_with_jitter(target_x, target_y)
    
    print("演示完成")