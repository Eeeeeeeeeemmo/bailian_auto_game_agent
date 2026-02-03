import os
import json

class RouteManager:
    def __init__(self, config_dir="routes"):
        """
        初始化线路管理器
        参数:
            config_dir: 配置文件目录
        """
        self.config_dir = config_dir
        self.routes = {}  # 存储所有路径配置
        self.current_route = None  # 当前激活的路径
        self.current_position = 0  # 当前在路径中的位置索引
        
        # 创建配置目录（如果不存在）
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir)
            print(f"创建线路配置目录: {self.config_dir}")
    
    def add_route(self, name, description=""):
        """
        添加新路径
        参数:
            name: 路径名称（唯一标识）
            description: 路径描述
        """
        if name in self.routes:
            print(f"错误: 路径 '{name}' 已存在")
            return False
        
        # 创建新路径配置
        self.routes[name] = {
            "description": description,
            "waypoints": [],  # 路点列表
            "loop": True,  # 是否循环
            "speed_profile": "normal"  # 速度配置：normal, fast, slow
        }
        
        # 保存配置
        self.save_config()
        print(f"添加路径成功: {name} - {description}")
        return True
    
    def remove_route(self, name):
        """
        删除路径
        参数:
            name: 路径名称
        """
        if name in self.routes:
            del self.routes[name]
            
            # 如果删除的是当前路径，重置当前路径
            if self.current_route == name:
                self.current_route = None
                self.current_position = 0
            
            self.save_config()
            print(f"删除路径成功: {name}")
            return True
        else:
            print(f"错误: 路径 '{name}' 不存在")
            return False
    
    def add_waypoint(self, route_name, turn_point_name, move_direction=None, move_time=1.0, delay=0.0, description=""):
        """
        向路径添加路点
        参数:
            route_name: 路径名称
            turn_point_name: 路点名称（用于标识路点）
            move_direction: 移动方向（弧度）
            move_time: 移动的持续时间（秒），控制移动距离
            delay: 到达路点后延迟时间（秒）
            description: 路点描述
        """
        if route_name not in self.routes:
            print(f"错误: 路径 '{route_name}' 不存在")
            return False
        
        # 添加路点
        waypoint = {
            "turn_point_name": turn_point_name,
            "move_direction": move_direction,
            "move_time": max(0.1, move_time),  # 确保移动时间至少为0.1秒
            "delay": max(0, delay),  # 确保延迟时间非负
            "description": description
        }
        
        self.routes[route_name]["waypoints"].append(waypoint)
        self.save_config()
        print(f"向路径 '{route_name}' 添加路点成功: {turn_point_name}")
        return True
    
    def remove_waypoint(self, route_name, index):
        """
        从路径中删除路点
        参数:
            route_name: 路径名称
            index: 路点索引
        """
        if route_name not in self.routes:
            print(f"错误: 路径 '{route_name}' 不存在")
            return False
        
        waypoints = self.routes[route_name]["waypoints"]
        if 0 <= index < len(waypoints):
            removed = waypoints.pop(index)
            self.save_config()
            print(f"从路径 '{route_name}' 删除路点成功: {removed['turn_point_name']} (索引 {index})")
            return True
        else:
            print(f"错误: 路点索引 '{index}' 无效")
            return False
    
    def set_route_loop(self, route_name, loop):
        """
        设置路径是否循环
        参数:
            route_name: 路径名称
            loop: 是否循环
        """
        if route_name not in self.routes:
            print(f"错误: 路径 '{route_name}' 不存在")
            return False
        
        self.routes[route_name]["loop"] = bool(loop)
        self.save_config()
        print(f"设置路径 '{route_name}' 循环模式: {'开启' if loop else '关闭'}")
        return True
    
    def set_speed_profile(self, route_name, profile):
        """
        设置路径速度配置
        参数:
            route_name: 路径名称
            profile: 速度配置 (normal, fast, slow)
        """
        valid_profiles = ["normal", "fast", "slow"]
        if profile not in valid_profiles:
            print(f"错误: 无效的速度配置 '{profile}'，有效选项: {', '.join(valid_profiles)}")
            return False
        
        if route_name not in self.routes:
            print(f"错误: 路径 '{route_name}' 不存在")
            return False
        
        self.routes[route_name]["speed_profile"] = profile
        self.save_config()
        print(f"设置路径 '{route_name}' 速度配置: {profile}")
        return True
    
    def activate_route(self, route_name, reset_position=True):
        """
        激活路径
        参数:
            route_name: 路径名称
            reset_position: 是否重置位置到起点
        """
        if route_name not in self.routes:
            print(f"错误: 路径 '{route_name}' 不存在")
            return False
        
        # 检查路径是否至少有一个路点
        if not self.routes[route_name]["waypoints"]:
            print(f"错误: 路径 '{route_name}' 没有路点，请先添加路点")
            return False
        
        self.current_route = route_name
        if reset_position:
            self.current_position = 0
        
        print(f"激活路径成功: {route_name} - 当前位置: {self.current_position}")
        return True
    
    def get_current_waypoint(self):
        """
        获取当前路点
        返回:
            当前路点配置字典，如果没有激活路径或到达终点且不循环则返回None
        """
        if not self.current_route or self.current_route not in self.routes:
            return None
        
        route = self.routes[self.current_route]
        waypoints = route["waypoints"]
        
        if not waypoints:
            return None
        
        # 确保位置索引有效
        if self.current_position >= len(waypoints):
            if route["loop"]:
                # 循环回到起点
                self.current_position = 0
            else:
                # 不循环且到达终点，返回None
                return None
        
        # 如果路点没有move_time属性，添加默认值1.0秒
        waypoint = waypoints[self.current_position]
        if "move_time" not in waypoint:
            waypoint["move_time"] = 1.0
        
        return waypoint
    
    def move_to_next_waypoint(self):
        """
        移动到下一个路点
        返回:
            是否成功移动
        """
        if not self.current_route or self.current_route not in self.routes:
            return False
        
        route = self.routes[self.current_route]
        waypoints = route["waypoints"]
        
        if not waypoints:
            return False
        
        # 检查是否已经到达终点且不循环
        if self.current_position >= len(waypoints):
            return False
        
        # 移动到下一个位置
        self.current_position += 1
        
        # 检查是否需要循环
        if self.current_position >= len(waypoints):
            if route["loop"]:
                self.current_position = 0
                print(f"路径 '{self.current_route}' 完成一轮，循环回到起点")
            else:
                # 不循环则保持在超出列表长度的位置，这样get_current_waypoint会返回None
                print(f"路径 '{self.current_route}' 已到达终点")
        
        return True
    
    def reset_route_position(self, route_name=None):
        """
        重置路径位置到起点
        参数:
            route_name: 路径名称，如果为None则重置当前路径
        """
        if route_name is None:
            if self.current_route:
                self.current_position = 0
                print(f"重置当前路径 '{self.current_route}' 位置到起点")
                return True
            else:
                print("错误: 没有激活的路径")
                return False
        else:
            if route_name == self.current_route:
                self.current_position = 0
                print(f"重置路径 '{route_name}' 位置到起点")
                return True
            else:
                print(f"错误: 路径 '{route_name}' 不是当前激活的路径")
                return False
    
    def list_routes(self):
        """
        列出所有路径
        返回:
            路径信息列表
        """
        return list(self.routes.items())
    
    def get_route_info(self, route_name):
        """
        获取路径详细信息
        参数:
            route_name: 路径名称
        返回:
            路径信息字典，如果不存在返回None
        """
        return self.routes.get(route_name)
    
    def save_config(self):
        """
        保存路径配置到文件
        """
        # 获取RouteManager所在目录的绝对路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(current_dir, self.config_dir, "routes_config.json")
        try:
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(self.routes, f, indent=2, ensure_ascii=False)
            print(f"路径配置已保存到: {config_path}")
        except Exception as e:
            print(f"保存路径配置失败: {e}")
    
    def load_config(self):
        """
        从文件加载路径配置
        """
        # 获取RouteManager所在目录的绝对路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(current_dir, self.config_dir, "routes_config.json")
        if not os.path.exists(config_path):
            print(f"路径配置文件不存在: {config_path}")
            return False
        
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                self.routes = json.load(f)
            
            # 重置当前路径信息
            self.current_route = None
            self.current_position = 0
            
            print(f"成功加载 {len(self.routes)} 条路径配置")
            return True
        except Exception as e:
            print(f"加载路径配置失败: {e}")
            return False
    
    def export_route(self, route_name, file_path=None):
        """
        导出路径配置
        参数:
            route_name: 路径名称
            file_path: 导出文件路径，如果为None则使用默认路径
        """
        if route_name not in self.routes:
            print(f"错误: 路径 '{route_name}' 不存在")
            return False
        
        if not file_path:
            file_path = os.path.join(self.config_dir, f"{route_name}_export.json")
        
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(self.routes[route_name], f, indent=2, ensure_ascii=False)
            print(f"路径 '{route_name}' 已导出到: {file_path}")
            return True
        except Exception as e:
            print(f"导出路径配置失败: {e}")
            return False
    
    def import_route(self, file_path, new_name=None):
        """
        导入路径配置
        参数:
            file_path: 导入文件路径
            new_name: 新路径名称，如果为None则使用原名称
        """
        if not os.path.exists(file_path):
            print(f"错误: 文件不存在: {file_path}")
            return False
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                route_data = json.load(f)
            
            # 确定路径名称
            if new_name:
                route_name = new_name
            else:
                # 从文件名提取名称
                base_name = os.path.basename(file_path)
                if base_name.endswith("_export.json"):
                    route_name = base_name[:-12]  # 移除"_export.json"
                elif base_name.endswith(".json"):
                    route_name = base_name[:-5]  # 移除".json"
                else:
                    route_name = "imported_route"
            
            # 检查名称是否冲突
            counter = 1
            original_name = route_name
            while route_name in self.routes:
                route_name = f"{original_name}_{counter}"
                counter += 1
            
            # 导入路径
            self.routes[route_name] = route_data
            self.save_config()
            print(f"路径导入成功: {route_name}")
            return True
        except Exception as e:
            print(f"导入路径配置失败: {e}")
            return False

# 示例用法
if __name__ == "__main__":
    # 创建线路管理器实例
    manager = RouteManager()
    
    # 加载配置
    manager.load_config()
    
    # 列出所有路径
    print("当前路径列表:")
    for name, config in manager.list_routes():
        print(f"- {name}: {config['description']}, 路点数量: {len(config['waypoints'])}")
    
    print("线路管理器初始化完成")