import os
import sys
import time
import json
import keyboard

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from game_agent import GameAgent
from capture import ScreenCapture
from mouse_controller import MouseController

class Utils:
    def __init__(self, agent=None, capturer=None, mouse=None, config=None):
        """
        初始化工具类实例
        
        Args:
            agent: GameAgent实例，如果不提供则自动创建
            capturer: ScreenCapture实例，如果不提供则自动创建
            mouse: MouseController实例，如果不提供则自动创建
            config: 配置字典，如果不提供则自动加载
        """
        # 使用提供的实例或创建新实例
        self.agent = agent if agent else GameAgent()
        self.capturer = capturer if capturer else ScreenCapture()
        self.mouse = mouse if mouse else MouseController(move_duration=0.1)
        
        # 使用提供的配置或加载新配置
        self.config = config if config else self._load_config()
        
        # 模板路径配置
        self.map_template_path = "templates/map.png"
        self.close_button_template_path = "templates/close_map.png"
        
        # 从配置文件读取坐标
        self.map_coords = tuple(self.config['ui_elements']['map_icon']['coords'])
        self.back_coords = tuple(self.config['ui_elements']['back_home']['coords'])
        self.back_home_confirm_coords = tuple(self.config['ui_elements']['back_home_confirm']['coords'])
    
    def _load_config(self):
        """
        加载游戏配置文件
        """
        config_path = "game_config.json"
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"✓ 配置文件加载成功: {config_path}")
            return config
        else:
            print(f"错误: 配置文件不存在: {config_path}")
            sys.exit(1)
    


    
    def wait_with_config_delay(self, delay_name, default_delay, message):
        """
        根据配置文件中的设置等待指定时间
        
        Args:
            delay_name: 配置文件中的延迟名称
            default_delay: 默认延迟时间（如果配置中没有指定）
            message: 要打印的等待消息
        """
        delay = self.config.get('timing', {}).get(delay_name, default_delay)
        print(f"{message} ({delay}秒)...")
        time.sleep(delay)
    
    def open_map(self):
        """
        打开地图（考虑游戏屏幕的位置）
        """
        print("\n=== 打开地图操作 ===")
        
        # 设置捕获器的区域为游戏区域
        self.capturer.region = self.agent.region_of_interest
        
        # 将配置文件中的相对坐标转换为屏幕上的绝对坐标
        abs_map_x, abs_map_y = self.convert_relative_to_absolute(self.map_coords)
        
        if self.agent.region_of_interest:
            print(f"游戏区域位置: {self.agent.region_of_interest[:2]}")
            print(f"配置文件中的地图相对坐标: {self.map_coords}")
            print(f"转换后的屏幕绝对坐标: ({abs_map_x}, {abs_map_y})")
            print(f"点击地图位置打开地图")
        else:
            print(f"游戏区域未设置，使用原始坐标点击地图")
            print(f"从配置文件读取地图位置: {self.map_coords}")
            
        self.mouse.click(abs_map_x, abs_map_y)
        
        # 等待地图打开
        self.wait_with_config_delay('open_map_delay', 1.0, '等待地图打开')
        
        print("✓ 地图打开操作已执行")
        
        # 等待地图完全显示
        self.wait_with_config_delay('map_display_duration', 1.0, '等待地图完全显示')
    

    
    def close_map(self):
        """
        关闭地图（直接使用配置文件中的相对坐标）
        """
        print("\n=== 关闭地图操作 ===")
        
        # 从配置文件中获取关闭按钮的相对坐标
        close_button_config = self.config['ui_elements']['close_map_button']
        close_coords = tuple(close_button_config['coords'])
        
        print(f"从配置文件读取关闭按钮相对坐标: {close_coords}")
        
        # 将配置文件中的相对坐标转换为屏幕上的绝对坐标
        abs_close_x, abs_close_y = self.convert_relative_to_absolute(close_coords)
        
        if self.agent.region_of_interest:
            print(f"游戏区域位置: {self.agent.region_of_interest[:2]}")
            print(f"转换后的屏幕绝对坐标: ({abs_close_x}, {abs_close_y})")
            print(f"点击关闭按钮坐标")
        else:
            print(f"游戏区域未设置，使用原始坐标点击关闭按钮")
            
        self.mouse.click(abs_close_x, abs_close_y)
        
        # 等待地图关闭
        self.wait_with_config_delay('open_map_delay', 1.0, '等待地图关闭')
        
        print("✓ 地图关闭操作已执行")
        return True

    def back_home(self):
        """
        回城（考虑游戏屏幕的位置）
        """
        print("\n=== 返回基地 ===")

        # 设置捕获器的区域为游戏区域
        self.capturer.region = self.agent.region_of_interest

        # 将配置文件中的相对坐标转换为屏幕上的绝对坐标
        abs_back_x, abs_back_y = self.convert_relative_to_absolute(self.back_coords)

        if self.agent.region_of_interest:
            print(f"游戏区域位置: {self.agent.region_of_interest[:2]}")
            print(f"转换后的回城按钮绝对坐标: ({abs_back_x}, {abs_back_y})")
        else:
            print(f"游戏区域未设置，使用原始坐标点击回城按钮")
            print(f"从配置文件读取回城按钮位置: {self.back_coords}")
            
        self.mouse.click(abs_back_x, abs_back_y)

        # 等待回城弹窗
        self.wait_with_config_delay('short_delay', 0.5, '等待回城弹窗')

        # 将配置文件中的相对坐标转换为屏幕上的绝对坐标
        abs_confirm_x, abs_confirm_y = self.convert_relative_to_absolute(self.back_home_confirm_coords)
        
        if self.agent.region_of_interest:
            print(f"游戏区域位置: {self.agent.region_of_interest[:2]}")
            print(f"转换后的确认按钮绝对坐标: ({abs_confirm_x}, {abs_confirm_y})")
        else:
            print(f"游戏区域未设置，使用原始坐标点击确认按钮")
            print(f"从配置文件读取确认按钮位置: {self.back_home_confirm_coords}")
            
        # 点击确认按钮
        self.mouse.click(abs_confirm_x, abs_confirm_y)
        
        # 等待回城
        self.wait_with_config_delay('travel_delay', 10.0, '等待回城')

        print("✓ 回城操作已执行")

        # 等待地图完全显示
        self.wait_with_config_delay('map_display_duration', 1.0, '等待地图完全显示')

    def load_config(self, config_path="game_config.json"):
        """
        加载游戏配置文件
        Args:
            config_path: 配置文件路径
        Returns:
            dict: 配置字典
        """
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"✓ 配置文件加载成功: {config_path}")
            return config
        else:
            print(f"错误: 配置文件不存在: {config_path}")
            return None
    
    def convert_relative_to_absolute(self, relative_coords, game_region=None):
        """
        将相对坐标转换为绝对坐标
        
        Args:
            relative_coords: 相对坐标元组 (x, y)
            game_region: 可选参数，游戏区域 (x, y, width, height)，如果不提供则使用agent的region_of_interest
        
        Returns:
            tuple: 绝对坐标元组 (x, y)
        """
        if game_region is None:
            game_region = self.agent.region_of_interest
        
        if game_region:
            # 游戏区域坐标
            game_x, game_y, game_width, game_height = game_region
            
            # 将配置文件中的相对坐标转换为屏幕上的绝对坐标
            abs_x = game_x + relative_coords[0]
            abs_y = game_y + relative_coords[1]
            
            return (abs_x, abs_y)
        else:
            # 如果未设置游戏区域，返回原始坐标（兼容旧行为）
            return relative_coords
    
    def check_template_exists(self, template_path):
        """
        检查模板文件是否存在
        Args:
            template_path: 模板文件路径
        Returns:
            bool: 如果文件存在返回True，否则返回False
        """
        if os.path.exists(template_path):
            print(f"✓ 模板文件存在: {template_path}")
            return True
        else:
            print(f"错误: 模板文件不存在: {template_path}")
            return False
