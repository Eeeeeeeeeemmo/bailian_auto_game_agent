import os
import sys
import time
import json
from game_agent import GameAgent
from mouse_controller import MouseController
from capture import ScreenCapture

class MapNavigator:
    def __init__(self):
        """
        初始化地图导航器
        """
        # 创建游戏代理、鼠标控制器和屏幕捕获器
        self.agent = GameAgent()
        self.mouse = MouseController(move_duration=0.1)
        self.capturer = ScreenCapture()
        
        # 加载配置文件
        self.config = self._load_config()
        
        # UI元素坐标
        self.ui_elements = self.config['ui_elements']
        
        # 游戏地图结构
        self.game_map = self.config['game_map']
        
        # 当前位置信息
        self.current_continent = None
        self.current_map = None
        
        print("地图导航器初始化完成")
        print("当前支持的地图板块:")
        for continent_name in self.game_map.keys():
            print(f"  - {continent_name}")
            for map_name in self.game_map[continent_name]['maps'].keys():
                print(f"    + {map_name}")
    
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
    
    def setup_game_region(self):
        """
        设置游戏区域
        """
        print("\n=== 设置游戏区域 ===")
        print("请按住鼠标左键并拖动来选择游戏区域，松开鼠标完成选择...")
        
        # 调用GameAgent的方法设置游戏区域
        self.agent.set_game_region()
        
        # 等待区域设置完成
        while not self.agent.region_of_interest:
            time.sleep(0.1)
        
        # 设置捕获器的区域
        self.capturer.region = self.agent.region_of_interest
        
        print(f"✓ 游戏区域设置成功: {self.agent.region_of_interest}")
    
    def open_map(self):
        """
        打开地图
        """
        print("\n=== 打开地图 ===")
        
        # 使用配置文件中的坐标点击打开地图
        map_coords = tuple(self.ui_elements['map_icon']['coords'])
        print(f"点击地图图标: {map_coords}")
        self.mouse.click(map_coords[0], map_coords[1])
        
        # 等待地图打开
        open_delay = self.config.get('timing', {}).get('open_map_delay', 1.0)
        time.sleep(open_delay)
        
        print("✓ 地图打开成功")
    
    def close_map(self):
        """
        关闭地图
        """
        print("\n=== 关闭地图 ===")
        
        # 查找并点击关闭按钮
        close_button_coords = tuple(self.ui_elements['close_map_button']['coords'])
        
        # 在关闭按钮周围搜索以提高精度
        search_radius = 30
        search_region = (
            max(0, close_button_coords[0] - search_radius),
            max(0, close_button_coords[1] - search_radius),
            search_radius * 2,
            search_radius * 2
        )
        
        # 保存原始区域
        original_region = self.capturer.region
        
        # 设置搜索区域
        self.capturer.region = (
            original_region[0] + search_region[0],
            original_region[1] + search_region[1],
            search_region[2],
            search_region[3]
        )
        
        # 查找关闭按钮
        result, score = self.capturer.find_template(
            "templates/close_map.png",
            threshold=0.5,
            return_score=True
        )
        
        if result:
            # 转换为原始坐标
            click_x = close_button_coords[0] - search_radius + (result[0] - self.capturer.region[0])
            click_y = close_button_coords[1] - search_radius + (result[1] - self.capturer.region[1])
            self.mouse.click(click_x, click_y)
            print(f"✓ 找到并点击关闭按钮: ({click_x}, {click_y}), 匹配度: {score:.2f}")
        else:
            # 直接使用配置坐标
            self.mouse.click(close_button_coords[0], close_button_coords[1])
            print(f"使用配置坐标点击关闭按钮: {close_button_coords}")
        
        # 恢复原始区域
        self.capturer.region = original_region
        
        # 等待地图关闭
        close_delay = self.config.get('timing', {}).get('open_map_delay', 1.0)
        time.sleep(close_delay)
        
        print("✓ 地图关闭成功")
    
    def travel_to_continent(self, continent_name):
        """
        前往指定板块
        
        Args:
            continent_name: 板块名称
        """
        if continent_name not in self.game_map:
            print(f"错误: 板块 '{continent_name}' 不存在")
            return False
        
        print(f"\n=== 前往板块: {continent_name} ===")
        
        # 打开地图
        self.open_map()
        
        # 查找板块传送点
        continent_entry = self.game_map[continent_name]
        if not continent_entry['entry_point'] or not continent_entry['entry_point']['coords']:
            print(f"错误: 板块 '{continent_name}' 的入口坐标未配置")
            self.close_map()
            return False
        
        entry_coords = tuple(continent_entry['entry_point']['coords'])
        print(f"点击板块入口: {continent_entry['entry_point']['name']} ({entry_coords})")
        self.mouse.click(entry_coords[0], entry_coords[1])
        
        # 等待传送
        travel_delay = self.config.get('timing', {}).get('travel_delay', 2.0)
        time.sleep(travel_delay)
        
        # 关闭地图
        self.close_map()
        
        # 更新当前位置
        self.current_continent = continent_name
        self.current_map = None
        
        print(f"✓ 已到达板块: {continent_name}")
        return True
    
    def travel_to_map(self, map_name):
        """
        前往指定地图
        
        Args:
            map_name: 地图名称
        """
        # 查找地图所在的板块
        target_continent = None
        target_map_entry = None
        
        for continent_name, continent_data in self.game_map.items():
            if map_name in continent_data['maps']:
                target_continent = continent_name
                target_map_entry = continent_data['maps'][map_name]
                break
        
        if not target_continent:
            print(f"错误: 地图 '{map_name}' 不存在")
            return False
        
        print(f"\n=== 前往地图: {map_name} ===")
        print(f"所属板块: {target_continent}")
        
        # 如果当前不在目标板块，先前往该板块
        if self.current_continent != target_continent:
            if not self.travel_to_continent(target_continent):
                return False
        
        # 打开地图
        self.open_map()
        
        # 查找地图传送点
        if not target_map_entry['entry_point'] or not target_map_entry['entry_point']['coords']:
            print(f"错误: 地图 '{map_name}' 的入口坐标未配置")
            self.close_map()
            return False
        
        entry_coords = tuple(target_map_entry['entry_point']['coords'])
        print(f"点击地图入口: {target_map_entry['entry_point']['name']} ({entry_coords})")
        self.mouse.click(entry_coords[0], entry_coords[1])
        
        # 等待传送
        travel_delay = self.config.get('timing', {}).get('travel_delay', 2.0)
        time.sleep(travel_delay)
        
        # 关闭地图
        self.close_map()
        
        # 更新当前位置
        self.current_continent = target_continent
        self.current_map = map_name
        
        print(f"✓ 已到达地图: {map_name}")
        return True
    
    def travel_to_waypoint(self, waypoint_name, map_name=None):
        """
        前往指定传送点
        
        Args:
            waypoint_name: 传送点名称
            map_name: 地图名称（可选，如果未提供则在当前地图查找）
        """
        if not map_name:
            if not self.current_map:
                print("错误: 请指定地图名称或先导航到某个地图")
                return False
            map_name = self.current_map
        
        # 查找地图
        target_continent = None
        target_map_entry = None
        
        for continent_name, continent_data in self.game_map.items():
            if map_name in continent_data['maps']:
                target_continent = continent_name
                target_map_entry = continent_data['maps'][map_name]
                break
        
        if not target_continent:
            print(f"错误: 地图 '{map_name}' 不存在")
            return False
        
        # 查找传送点
        target_waypoint = None
        for waypoint in target_map_entry['waypoints']:
            if waypoint['name'] == waypoint_name:
                target_waypoint = waypoint
                break
        
        if not target_waypoint:
            print(f"错误: 传送点 '{waypoint_name}' 在地图 '{map_name}' 中不存在")
            return False
        
        print(f"\n=== 前往传送点: {waypoint_name} ===")
        print(f"所属地图: {map_name}, 所属板块: {target_continent}")
        
        # 如果当前不在目标地图，先前往该地图
        if self.current_map != map_name:
            if not self.travel_to_map(map_name):
                return False
        
        # 打开地图
        self.open_map()
        
        # 查找传送点坐标
        if not target_waypoint['coords']:
            print(f"错误: 传送点 '{waypoint_name}' 的坐标未配置")
            self.close_map()
            return False
        
        waypoint_coords = tuple(target_waypoint['coords'])
        print(f"点击传送点: {waypoint_name} ({waypoint_coords})")
        self.mouse.click(waypoint_coords[0], waypoint_coords[1])
        
        # 等待传送
        travel_delay = self.config.get('timing', {}).get('travel_delay', 2.0)
        time.sleep(travel_delay)
        
        # 关闭地图
        self.close_map()
        
        print(f"✓ 已到达传送点: {waypoint_name}")
        return True
    
    def start_questing(self, continent_name, map_name, waypoints=None):
        """
        开始刷图任务
        
        Args:
            continent_name: 板块名称
            map_name: 地图名称
            waypoints: 传送点列表（可选）
        """
        print(f"\n=== 开始刷图任务 ===")
        print(f"目标板块: {continent_name}")
        print(f"目标地图: {map_name}")
        
        # 前往指定地图
        if not self.travel_to_map(map_name):
            print("任务失败: 无法到达目标地图")
            return False
        
        # 如果提供了传送点列表，依次访问
        if waypoints:
            print(f"要访问的传送点: {', '.join(waypoints)}")
            
            for waypoint in waypoints:
                if not self.travel_to_waypoint(waypoint, map_name):
                    print(f"任务失败: 无法到达传送点 {waypoint}")
                    return False
        
        print("\n✓ 刷图任务完成")
        return True
    
    def print_current_position(self):
        """
        打印当前位置信息
        """
        print(f"\n当前位置:")
        print(f"  板块: {self.current_continent or '未知'}")
        print(f"  地图: {self.current_map or '未知'}")

# 测试代码
if __name__ == "__main__":
    try:
        navigator = MapNavigator()
        
        # 设置游戏区域
        navigator.setup_game_region()
        
        # 打印当前位置
        navigator.print_current_position()
        
        # 示例：前往英雄大陆 -> 起始村庄
        if navigator.start_questing("英雄大陆", "起始村庄", ["新手村", "药店", "铁匠铺"]):
            print("\n刷图任务执行成功!")
        else:
            print("\n刷图任务执行失败!")
            
        # 打印当前位置
        navigator.print_current_position()
        
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"\n程序错误: {e}")
    finally:
        print("\n程序已退出")
