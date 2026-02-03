import time
import cv2
import numpy as np

class PerformanceOptimizer:
    def __init__(self):
        """
        性能优化器类
        提供各种性能优化方法
        """
        self.last_time = time.time()
        self.frame_count = 0
        self.fps = 0
        self.performance_stats = {}
    
    def measure_fps(self):
        """
        测量帧率
        返回: 当前帧率
        """
        self.frame_count += 1
        current_time = time.time()
        elapsed = current_time - self.last_time
        
        if elapsed >= 1.0:  # 每秒更新一次
            self.fps = self.frame_count / elapsed
            self.last_time = current_time
            self.frame_count = 0
        
        return self.fps
    
    def optimize_image(self, image, width=None, height=None):
        """
        优化图像以提高处理速度
        image: 输入图像
        width, height: 目标尺寸
        返回: 优化后的图像
        """
        if image is None:
            return None
        
        # 如果指定了尺寸，调整图像大小
        if width and height:
            image = cv2.resize(image, (width, height))
        
        # 转换为灰度图（如果需要）
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        return gray
    
    def start_timing(self, name):
        """
        开始计时
        name: 计时点名称
        """
        self.performance_stats[name] = {'start': time.time(), 'end': None}
    
    def end_timing(self, name):
        """
        结束计时
        name: 计时点名称
        返回: 耗时（秒）
        """
        if name in self.performance_stats:
            self.performance_stats[name]['end'] = time.time()
            elapsed = self.performance_stats[name]['end'] - self.performance_stats[name]['start']
            return elapsed
        return 0
    
    def get_performance_report(self):
        """
        获取性能报告
        返回: 性能报告字符串
        """
        report = f"FPS: {self.fps:.2f}\n"
        report += "性能统计:\n"
        
        for name, stats in self.performance_stats.items():
            if stats['end'] is not None:
                elapsed = stats['end'] - stats['start']
                report += f"  - {name}: {elapsed*1000:.2f} ms\n"
        
        return report
    
    def limit_fps(self, target_fps):
        """
        限制帧率
        target_fps: 目标帧率
        """
        frame_time = 1.0 / target_fps
        current_time = time.time()
        elapsed = current_time - self.last_time
        
        if elapsed < frame_time:
            time.sleep(frame_time - elapsed)
        
        self.last_time = current_time
    
    def reduce_noise(self, image, method='gaussian'):
        """
        减少图像噪声
        image: 输入图像
        method: 降噪方法 ('gaussian', 'median', 'bilateral')
        返回: 降噪后的图像
        """
        if image is None:
            return None
        
        if method == 'gaussian':
            return cv2.GaussianBlur(image, (5, 5), 0)
        elif method == 'median':
            return cv2.medianBlur(image, 5)
        elif method == 'bilateral':
            return cv2.bilateralFilter(image, 9, 75, 75)
        
        return image
    
    def detect_motion(self, prev_frame, current_frame, threshold=1000):
        """
        检测运动
        prev_frame, current_frame: 前后两帧图像
        threshold: 运动阈值
        返回: 是否检测到运动
        """
        if prev_frame is None or current_frame is None:
            return False
        
        # 转换为灰度图
        if len(prev_frame.shape) > 2:
            prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
        else:
            prev_gray = prev_frame
            
        if len(current_frame.shape) > 2:
            current_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
        else:
            current_gray = current_frame
        
        # 高斯模糊
        prev_gray = cv2.GaussianBlur(prev_gray, (21, 21), 0)
        current_gray = cv2.GaussianBlur(current_gray, (21, 21), 0)
        
        # 计算差值
        frame_delta = cv2.absdiff(prev_gray, current_gray)
        thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
        
        # 扩展阈值图像填充孔洞
        thresh = cv2.dilate(thresh, None, iterations=2)
        
        # 查找轮廓
        contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 检查是否有足够大的轮廓
        for contour in contours:
            if cv2.contourArea(contour) > threshold:
                return True
        
        return False

# 性能优化示例用法
if __name__ == "__main__":
    optimizer = PerformanceOptimizer()
    
    print("性能优化器测试")
    
    # 测试FPS测量
    for i in range(30):
        fps = optimizer.measure_fps()
        print(f"FPS: {fps:.2f}", end='\r')
        time.sleep(0.03)  # 模拟30fps
    
    print("\n性能优化器测试完成")