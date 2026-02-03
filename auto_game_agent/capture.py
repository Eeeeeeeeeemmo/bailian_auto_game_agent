import cv2
import numpy as np
from PIL import ImageGrab
import pytesseract
import re

class ScreenCapture:
    def __init__(self, region=None):
        """
        初始化屏幕捕获类
        region: (left, top, width, height)，捕获区域，默认为全屏
        """
        self.region = region
    
    def capture_screen(self):
        """
        捕获屏幕图像
        返回: numpy数组格式的图像
        """
        try:
            if self.region:
                # 捕获指定区域
                # 确保region格式正确：(left, top, width, height) -> (left, top, right, bottom)
                left, top, width, height = self.region
                right = left + width
                bottom = top + height
                screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
            else:
                # 捕获全屏
                screenshot = ImageGrab.grab()
            
            # 转换为numpy数组
            img = np.array(screenshot)
            # 转换为BGR格式（OpenCV使用）
            img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
            return img
        except Exception as e:
            print(f"屏幕捕获错误: {e}")
            return None
    
    def find_template(self, template_path, threshold=0.8, return_score=False):
        """
        在屏幕上查找模板图像
        template_path: 模板图像路径
        threshold: 匹配阈值
        return_score: 是否返回匹配得分
        返回: 如果return_score为False，返回匹配位置的中心点坐标 (x, y) 或None；
              如果return_score为True，返回(中心点坐标, 得分)元组或(None, 0)
        """
        try:
            # 捕获屏幕
            screen_img = self.capture_screen()
            if screen_img is None:
                return (None, 0) if return_score else None
            
            # 读取模板
            template = cv2.imread(template_path)
            if template is None:
                print(f"无法读取模板图像: {template_path}")
                return (None, 0) if return_score else None
            
            # 增加调试信息
            screen_height, screen_width = screen_img.shape[:2]
            template_height, template_width = template.shape[:2]
            print(f"调试信息:")
            print(f"  - 捕获区域: {self.region}")
            print(f"  - 屏幕图像尺寸: ({screen_width}, {screen_height})")
            print(f"  - 模板图像尺寸: ({template_width}, {template_height})")
            
            # 检查模板是否大于屏幕图像
            if template_width > screen_width or template_height > screen_height:
                print(f"警告: 模板图像({template_width}x{template_height})大于屏幕图像({screen_width}x{screen_height})")
                print(f"模板匹配可能失败，因为模板太大无法在屏幕图像中找到")
                
                # 尝试缩小模板以适应屏幕图像
                scale_factor = min(screen_width / template_width, screen_height / template_height) * 0.9
                new_width = int(template_width * scale_factor)
                new_height = int(template_height * scale_factor)
                print(f"尝试缩小模板到: ({new_width}x{new_height})")
                template = cv2.resize(template, (new_width, new_height))
                template_height, template_width = template.shape[:2]
            
            # 尝试多种匹配方法
            match_methods = [
                (cv2.TM_CCOEFF_NORMED, "TM_CCOEFF_NORMED"),
                (cv2.TM_CCORR_NORMED, "TM_CCORR_NORMED"),
                (cv2.TM_SQDIFF_NORMED, "TM_SQDIFF_NORMED")
            ]
            
            best_match = (None, -1.0, None)
            
            for method, method_name in match_methods:
                # 进行模板匹配
                result = cv2.matchTemplate(screen_img, template, method)
                
                if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
                    # 平方差匹配方法，越小越好
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    print(f"  - 方法 {method_name}: min_val={min_val:.4f}, max_val={max_val:.4f}")
                    if min_val < 1.0 - best_match[1]:  # 转换为与其他方法相同的比较方式
                        best_match = (min_loc, 1.0 - min_val, method_name)
                else:
                    # 相关匹配方法，越大越好
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    print(f"  - 方法 {method_name}: min_val={min_val:.4f}, max_val={max_val:.4f}")
                    if max_val > best_match[1]:
                        best_match = (max_loc, max_val, method_name)
            
            best_loc, best_val, best_method = best_match
            print(f"  - 最佳匹配方法: {best_method}, 匹配度: {best_val:.4f}")
            
            # 如果匹配度大于阈值，返回中心点坐标
            if best_val >= threshold:
                # 计算中心点
                center_x = best_loc[0] + template_width // 2
                center_y = best_loc[1] + template_height // 2
                
                # 如果指定了区域，需要加上区域的偏移量
                if self.region:
                    center_x += self.region[0]
                    center_y += self.region[1]
                
                # 返回坐标和得分
                if return_score:
                    return ((center_x, center_y), best_val)
                return (center_x, center_y)
            
            # 未找到匹配
            if return_score:
                return (None, best_val)
            return None
        except Exception as e:
            print(f"模板匹配错误: {e}")
            import traceback
            traceback.print_exc()
            return (None, 0) if return_score else None
    
    def find_color(self, target_color, tolerance=30):
        """
        在屏幕上查找指定颜色
        target_color: (B, G, R) 格式的目标颜色
        tolerance: 颜色容差
        返回: 找到的颜色区域的中心点坐标列表
        """
        try:
            # 捕获屏幕
            screen_img = self.capture_screen()
            if screen_img is None:
                return []
            
            # 定义颜色范围
            lower = np.array([max(0, c - tolerance) for c in target_color])
            upper = np.array([min(255, c + tolerance) for c in target_color])
            
            # 创建颜色掩码
            mask = cv2.inRange(screen_img, lower, upper)
            
            # 查找轮廓
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # 计算每个轮廓的中心点
            centers = []
            for contour in contours:
                if cv2.contourArea(contour) > 10:  # 忽略太小的轮廓
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        
                        # 如果指定了区域，需要加上区域的偏移量
                        if self.region:
                            cx += self.region[0]
                            cy += self.region[1]
                        
                        centers.append((cx, cy))
            
            return centers
        except Exception as e:
            print(f"颜色查找错误: {e}")
            return []
    
    def recognize_text(self, roi=None, preprocess=True):
        """
        识别屏幕上的文字
        Args:
            roi: 感兴趣区域 (x, y, width, height)，如果不提供则使用整个捕获区域
            preprocess: 是否对图像进行预处理
        Returns:
            tuple: (识别到的文字, 是否因为Tesseract未安装而失败)
        """
        try:
            # 捕获屏幕图像
            img = self.capture_screen()
            if img is None:
                return "", False
            
            # 如果指定了ROI，裁剪图像
            if roi:
                x, y, width, height = roi
                # 确保ROI在图像范围内
                img_height, img_width = img.shape[:2]
                x = max(0, x)
                y = max(0, y)
                width = min(width, img_width - x)
                height = min(height, img_height - y)
                
                if width > 0 and height > 0:
                    img = img[y:y+height, x:x+width]
            
            # 图像预处理
            if preprocess:
                # 转换为灰度图
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                
                # 应用阈值处理
                _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
                
                # 高斯模糊去除噪点
                processed_img = cv2.GaussianBlur(binary, (5, 5), 0)
            else:
                processed_img = img
            
            # 使用Tesseract进行文字识别
            text = pytesseract.image_to_string(processed_img, lang='eng', 
                                             config='--psm 6 --oem 3 -c tessedit_char_whitelist=0123456789,()')
            
            return text.strip(), False
        except pytesseract.TesseractNotFoundError:
            print("文字识别错误: Tesseract OCR未安装或不在PATH环境变量中")
            print("请从 https://github.com/tesseract-ocr/tesseract 下载并安装Tesseract OCR")
            print("安装完成后，确保将Tesseract的安装路径添加到系统的PATH环境变量中")
            return "", True
        except Exception as e:
            print(f"文字识别错误: {e}")
            import traceback
            traceback.print_exc()
            return "", False
    
    def extract_coordinates(self, text):
        """
        从文本中提取坐标格式 (x,y)
        Args:
            text: 包含坐标的文本
        Returns:
            tuple: (x, y) 坐标元组，如果没有找到则返回 None
        """
        try:
            # 匹配 (数字,数字) 格式
            pattern = r'\((\d+),(\d+)\)'
            match = re.search(pattern, text)
            
            if match:
                x = int(match.group(1))
                y = int(match.group(2))
                return (x, y)
            
            return None
        except Exception as e:
            print(f"坐标提取错误: {e}")
            return None
    
    def recognize_coordinates(self, roi=None):
        """
        识别屏幕上的坐标
        Args:
            roi: 感兴趣区域 (x, y, width, height)，如果不提供则使用整个捕获区域
        Returns:
            tuple: (x, y) 坐标元组，如果没有找到则返回 None
        """
        # 识别文字
        text, tesseract_error = self.recognize_text(roi)
        
        # 只有在Tesseract正常工作时才显示识别结果
        if not tesseract_error:
            print(f"识别到的文字: '{text}'")
            
            # 提取坐标
            coordinates = self.extract_coordinates(text)
            
            if coordinates:
                print(f"提取到的坐标: {coordinates}")
            else:
                print("未提取到坐标")
            
            return coordinates
        else:
            # Tesseract未安装，直接返回None，避免多余的信息
            return None
    
    def show_debug_window(self):
        """
        显示调试窗口，实时显示捕获的屏幕
        """
        try:
            cv2.namedWindow("Screen Capture", cv2.WINDOW_NORMAL)
            while True:
                img = self.capture_screen()
                if img is not None:
                    cv2.imshow("Screen Capture", img)
                
                # 按'q'退出
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cv2.destroyAllWindows()
        except Exception as e:
            print(f"调试窗口错误: {e}")
            cv2.destroyAllWindows()

# 示例用法
if __name__ == "__main__":
    # 创建捕获实例
    capturer = ScreenCapture()
    
    # 显示调试窗口
    print("按 'q' 键退出调试窗口")
    capturer.show_debug_window()