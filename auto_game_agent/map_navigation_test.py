import time
import keyboard
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from game_agent import GameAgent

def main():
    """
    地图导航测试主函数 - 使用战神陵路线
    """
    print("=== 战神陵路线导航测试 ===")
    print("\n本测试将使用战神陵刷图路线执行自动导航：")
    print("1. 设置游戏区域")
    print("2. 加载战神陵路线配置")
    print("3. 启动自动导航")

    try:
        # 创建游戏代理实例
        agent = GameAgent()
        
        # 步骤1：设置游戏区域
        print("\n=== 设置游戏区域 ===")
        print("请按住鼠标左键并拖动来选择游戏区域，松开鼠标完成选择...")
        agent.set_game_region()
        
        # 等待区域设置完成
        while not agent.region_of_interest:
            time.sleep(0.1)
            
            # 按ESC键退出
            if keyboard.is_pressed('esc'):
                print("\n程序已退出")
                return
        
        print(f"✓ 游戏区域设置成功: {agent.region_of_interest}")
        
        # 步骤2：加载战神陵路线配置
        route_name = "war_god_tomb_route"
        print(f"\n加载路线配置: {route_name}")
        
        # 列出可用路线
        print("\n可用路线:")
        routes = agent.route_manager.list_routes()
        if not routes:
            print("  无可用路线，请检查routes_config.json配置文件")
            return
            
        for i, (name, config) in enumerate(routes, 1):
            print(f"  {i}. {name}: {config['description']}")
        
        # 检查战神陵路线是否存在
        if route_name not in agent.route_manager.routes:
            print(f"\n错误: 路线 '{route_name}' 不存在")
            print("请检查routes/routes_config.json文件中的路线配置")
            return
        
        # 步骤3：启动自动导航
        print(f"\n启动导航路线: {route_name}")
        print("导航控制:")
        print("  - 按空格键: 暂停/继续导航")
        print("  - 按ESC键: 退出程序")
        
        # 设置配置参数（根据需要调整）
        agent.set_config(
            move_interval=0.3,
            max_move_distance=150,
            use_goal_detection=False,
            navigate_move_duration=2.0  # 导航移动持续时间
        )
        
        # 激活路线并开始导航
        if agent.navigate_route(route_name):
            # 启动主循环
            agent.start()
            
            print("\n导航已启动！")
            print("角色将按照战神陵路线自动移动")
            
            # 运行导航步骤
            try:
                while agent.running:
                    agent.navigate_step()
                    time.sleep(0.1)
                    
                    # 检查退出键
                    if keyboard.is_pressed('esc'):
                        print("\n检测到ESC键，停止导航")
                        break
            finally:
                agent.stop()
                agent.stop_navigation()
        else:
            print("\n启动导航失败")
            return
        
        print("\n=== 测试完成 ===")
        print("导航已停止！")
        
    except KeyboardInterrupt:
        print("\n测试被用户中断")
    except Exception as e:
        print(f"\n测试发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n程序已退出")

if __name__ == "__main__":
    main()
