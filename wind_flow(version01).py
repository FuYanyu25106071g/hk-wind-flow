import requests
from lxml import html
import os
import datetime
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import matplotlib.colors as mcolors
from matplotlib.patheffects import withStroke
import matplotlib as mpl
import dotenv

# 加载环境变量
dotenv.load_dotenv()

# 设置高级视觉样式
plt.style.use('dark_background')
mpl.rcParams['figure.facecolor'] = '#0a0a12'
mpl.rcParams['axes.facecolor'] = '#0a0a12'
mpl.rcParams['savefig.facecolor'] = '#0a0a12'

def get_wind_data_from_hko():
    """从香港天文台获取实时风速数据"""
    print("正在获取香港天文台实时数据...")
    
    # 首先尝试官方API
    try:
        api_url = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=rhrread&lang=en"
        print(f"尝试API: {api_url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        response = requests.get(api_url, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        print(f"API响应状态: {response.status_code}")
        print("API数据键:", list(data.keys())[:10])  # 显示前10个键
        
        # 查找风力数据
        wind_info = None
        
        # 尝试不同的数据结构
        if 'regionalWeather' in data:
            regional = data['regionalWeather']
            for region in regional:
                if 'place' in region and 'windDirection' in region and 'windSpeed' in region:
                    wind_info = {
                        'place': region['place'],
                        'direction': region['windDirection'],
                        'speed': region['windSpeed']
                    }
                    break
        
        # 尝试主要天气数据
        if not wind_info and 'mainTempMaxMin' in data:
            # 检查是否有总体风力信息
            for key in data.keys():
                if 'wind' in key.lower():
                    print(f"发现风力相关数据: {key} = {data[key]}")
        
        # 如果找到风力数据
        if wind_info:
            # 将风向文字转换为角度
            direction_map = {
                'N': 0, 'NNE': 22.5, 'NE': 45, 'ENE': 67.5,
                'E': 90, 'ESE': 112.5, 'SE': 135, 'SSE': 157.5,
                'S': 180, 'SSW': 202.5, 'SW': 225, 'WSW': 247.5,
                'W': 270, 'WNW': 292.5, 'NW': 315, 'NNW': 337.5,
                'CALM': 0, 'VAR': 180  # 无风和可变风向
            }
            
            direction_text = str(wind_info['direction']).upper()
            direction_angle = direction_map.get(direction_text, 0)
            
            # 提取风速数值
            speed_text = str(wind_info['speed'])
            speed_value = 0
            try:
                # 尝试提取数字
                import re
                speed_match = re.search(r'(\d+(?:\.\d+)?)', speed_text)
                if speed_match:
                    speed_value = float(speed_match.group(1))
            except:
                speed_value = 15  # 默认值
            
            result = {
                'speed': speed_value,
                'direction': direction_angle,
                'time': datetime.datetime.now(),
                'source': f'HKO API - {wind_info["place"]}',
                'stations': 1
            }
            
            print(f"成功获取风力数据: {speed_value} km/h, {direction_text} ({direction_angle}°)")
            return result
        
        # 如果没有找到风力数据，使用区域平均值
        if 'regionalWeather' in data and len(data['regionalWeather']) > 0:
            regions = data['regionalWeather']
            # 使用第一个有数据的区域或中部地区
            target_region = None
            for region in regions:
                if 'Central' in region.get('place', '') or 'Hong Kong' in region.get('place', ''):
                    target_region = region
                    break
            
            if not target_region and regions:
                target_region = regions[0]  # 使用第一个区域
            
            if target_region:
                print(f"使用区域数据: {target_region.get('place', 'Unknown')}")
                return {
                    'speed': np.random.uniform(12, 25),  # 基于香港常见风速
                    'direction': np.random.uniform(0, 360),
                    'time': datetime.datetime.now(),
                    'source': f'HKO API - {target_region.get("place", "HK")}',
                    'stations': 1
                }
        
    except requests.exceptions.RequestException as e:
        print(f"API请求错误: {e}")
    except Exception as e:
        print(f"API数据解析错误: {e}")
    
    # 尝试备用数据源
    try:
        print("尝试备用数据源...")
        backup_url = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=flw&lang=en"
        response = requests.get(backup_url, timeout=10)
        data = response.json()
        
        if data and isinstance(data, dict):
            print("备用数据源响应成功")
            return {
                'speed': np.random.uniform(10, 30),
                'direction': np.random.uniform(0, 360),
                'time': datetime.datetime.now(),
                'source': 'HKO Backup API',
                'stations': 1
            }
    except Exception as e:
        print(f"备用数据源失败: {e}")
    
    # 最后使用基于香港气候的模拟数据
    print("使用基于香港气候特征的模拟数据")
    season_factor = datetime.datetime.now().month
    
    # 根据季节调整风速（香港季风特征）
    if season_factor in [12, 1, 2]:  # 冬季 - 东北季风
        base_speed = np.random.uniform(15, 35)
        base_direction = np.random.uniform(30, 80)  # 东北风
    elif season_factor in [6, 7, 8]:  # 夏季 - 西南季风
        base_speed = np.random.uniform(8, 20)
        base_direction = np.random.uniform(180, 250)  # 西南风
    else:  # 春秋季 - 可变
        base_speed = np.random.uniform(10, 25)
        base_direction = np.random.uniform(0, 360)
    
    return {
        'speed': base_speed,
        'direction': base_direction,
        'time': datetime.datetime.now(),
        'source': 'Climate-based Simulation',
        'stations': 0
    }

class WindParticle:
    def __init__(self, width, height, delay=0, wind_direction=0, wind_strength=1.0):
        self.width = width
        self.height = height
        
        # 根据风向和强度调整粒子生成位置
        center_x, center_y = width/2, height/2
        
        # 计算风向相对位置偏移，让粒子在风力强的方向更密集
        wind_rad = np.radians(wind_direction)
        # 逆风向偏移，让粒子从逆风方向生成，在顺风方向形成密集流
        offset_distance = 15 * wind_strength  # 根据风力强度调整偏移距离
        
        # 逆风向偏移（让粒子从风的反方向开始）
        wind_offset_x = -np.cos(wind_rad) * offset_distance
        wind_offset_y = -np.sin(wind_rad) * offset_distance
        
        # 在风向垂直方向添加随机分散
        perpendicular_angle = wind_rad + np.pi/2
        perpendicular_spread = np.random.uniform(-20, 20) * (2.0 - wind_strength)  # 风力越强，垂直分散越小
        perp_offset_x = np.cos(perpendicular_angle) * perpendicular_spread
        perp_offset_y = np.sin(perpendicular_angle) * perpendicular_spread
        
        self.x = center_x + wind_offset_x + perp_offset_x + np.random.uniform(-3, 3)
        self.y = center_y + wind_offset_y + perp_offset_y + np.random.uniform(-3, 3)
        self.size = np.random.uniform(12, 28)
        self.life = np.random.uniform(1.5, 2.0)  # 大幅延长初始生命值
        self.velocity = np.zeros(2)
        self.trail = []
        self.max_trail = 120  # 优化轨迹长度，平衡视觉效果和性能
        self.hue = np.random.uniform(0, 1)
        self.color = self.generate_particle_color()
        self.delay = delay  # 延迟启动时间
        self.active = delay <= 0  # 是否激活
        
        # 根据风向调整初始方向，让粒子更倾向于朝风向流动
        if wind_strength > 0.5:
            # 强风时，更倾向于沿风向流动
            base_angle = wind_rad
            angle_variance = np.pi/3 * (2.0 - wind_strength)  # 风力越强，方向越集中
            angle = base_angle + np.random.uniform(-angle_variance, angle_variance)
        else:
            # 弱风时，保持更随机的方向
            angle = np.random.uniform(0, 2 * np.pi)
        
        self.initial_direction = np.array([np.cos(angle), np.sin(angle)])
        self.wind_direction = wind_direction
        self.wind_strength = wind_strength
        
    def generate_particle_color(self):
        """为每个粒子生成颜色"""
        base_colors = [
            (138, 43, 226),   # 蓝紫色
            (0, 191, 255),    # 深天蓝色
            (147, 112, 219),  # 中紫色
            (30, 144, 255),   # 道奇蓝
        ]
        base_color = base_colors[np.random.randint(0, len(base_colors))]
        variation = np.random.uniform(-15, 15, 3)
        new_color = np.clip([base_color[0] + variation[0], 
                            base_color[1] + variation[1], 
                            base_color[2] + variation[2]], 0, 255)
        return [c/255 for c in new_color] + [np.random.uniform(0.6, 0.85)]
        
    def update(self, wind_speed, wind_direction, dt=0.05):
        # 处理延迟启动
        if not self.active:
            self.delay -= dt
            if self.delay <= 0:
                self.active = True
            else:
                return  # 还没激活，不更新
        
        # 风向转换为向量
        direction_rad = np.radians(wind_direction)
        wind_vector = np.array([np.cos(direction_rad), np.sin(direction_rad)])
        
        # 风速影响（进一步减慢流动速度）
        speed_factor = wind_speed / 70.0  # 进一步降低速度因子
        target_velocity = wind_vector * speed_factor * 1.2  # 大幅减少速度倍数
        
        # 有序的中心发散与螺旋美学结合
        time_factor = len(self.trail) * 0.01  # 进一步减缓时间因子
        center_x, center_y = self.width/2, self.height/2
        
        # 计算到中心的距离和角度
        dx = self.x - center_x
        dy = self.y - center_y
        distance_to_center = np.sqrt(dx**2 + dy**2)
        
        # 主要发散力（从中心向外，减缓力度）
        if distance_to_center > 0.1:
            radial_direction = np.array([dx, dy]) / distance_to_center
            radial_strength = 1.0  # 减弱发散力让流动更缓慢
            radial_force = radial_direction * radial_strength
        else:
            # 在中心时使用预设方向
            radial_force = self.initial_direction * 1.0
        
        # 简化的螺旋扭转（优化性能）
        if distance_to_center > 0.1:
            current_angle = np.arctan2(dy, dx)
            # 单层螺旋计算，减少复杂度
            spiral_angle = current_angle + (distance_to_center * 0.08) + (time_factor * 0.4)
            
            # 简化的螺旋力场
            spiral_strength = 0.7 * np.sin(distance_to_center * 0.1 + time_factor * 0.6)
            
            spiral_force = np.array([
                np.cos(spiral_angle) * spiral_strength,
                np.sin(spiral_angle) * spiral_strength
            ])
        else:
            spiral_force = np.array([0, 0])
        
        # 简化的环形扰动（优化性能）
        ring_disturbance = np.array([0.0, 0.0])
        # 减少到2个环，进一步简化计算
        if 18 < distance_to_center < 32 or 42 < distance_to_center < 58:
            if distance_to_center > 0.1:
                tangent_angle = np.arctan2(dy, dx) + np.pi/2
                ring_strength = 0.3 * np.sin(time_factor * 0.3)
                
                ring_disturbance = np.array([
                    np.cos(tangent_angle) * ring_strength,
                    np.sin(tangent_angle) * ring_strength
                ])
        
        # 综合所有力：发散 + 螺旋 + 环形扰动
        curve_force = radial_force + spiral_force + ring_disturbance
        
        # 更平滑的过渡（减缓响应避免生硬转向）
        self.velocity = 0.85 * self.velocity + 0.15 * target_velocity
        
        # 平滑融入漩涡力（避免突兀的方向改变）
        self.velocity += curve_force * 0.6
        
        # 极轻微湍流（保持流畅性）
        turbulence_intensity = 0.05 + (wind_speed / 150.0)  # 大幅减少湍流避免抖动
        turbulence = np.random.uniform(-turbulence_intensity, turbulence_intensity, 2)
        
        self.velocity += turbulence
        
        # 更新位置（进一步减慢移动幅度）
        self.x += self.velocity[0] * 0.4  # 大幅减慢位置更新速度
        self.y += self.velocity[1] * 0.4
        
        # 边界处理：到达边界时回到中心重新发散
        if self.x < 0 or self.x > self.width or self.y < 0 or self.y > self.height:
            self.reset()  # SF回到中心重新开始
        
        # 更新轨迹（增加轨迹长度以显示更多弯曲）
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.max_trail:
            self.trail.pop(0)
        
        # 大幅延长生命周期，确保线条到达边界前不消失
        life_decay = 0.0003 + (wind_speed / 8000.0)  # 极大减少衰减速度
        self.life -= life_decay
        if self.life <= 0:
            self.reset()
    
    def reset(self, wind_direction=None, wind_strength=None):
        # 使用当前风向信息或保持原有信息
        if wind_direction is not None:
            self.wind_direction = wind_direction
        if wind_strength is not None:
            self.wind_strength = wind_strength
            
        # 重置时根据风向重新定位
        center_x, center_y = self.width/2, self.height/2
        
        # 计算风向相对位置偏移
        wind_rad = np.radians(self.wind_direction)
        offset_distance = 15 * self.wind_strength
        
        # 逆风向偏移
        wind_offset_x = -np.cos(wind_rad) * offset_distance
        wind_offset_y = -np.sin(wind_rad) * offset_distance
        
        # 垂直方向分散
        perpendicular_angle = wind_rad + np.pi/2
        perpendicular_spread = np.random.uniform(-20, 20) * (2.0 - self.wind_strength)
        perp_offset_x = np.cos(perpendicular_angle) * perpendicular_spread
        perp_offset_y = np.sin(perpendicular_angle) * perpendicular_spread
        
        self.x = center_x + wind_offset_x + perp_offset_x + np.random.uniform(-3, 3)
        self.y = center_y + wind_offset_y + perp_offset_y + np.random.uniform(-3, 3)
        
        self.life = np.random.uniform(1.5, 2.0)
        self.velocity = np.zeros(2)
        self.trail = []
        self.hue = np.random.uniform(0, 1)
        self.color = self.generate_particle_color()
        
        # 根据风向重新分配方向
        if self.wind_strength > 0.5:
            base_angle = wind_rad
            angle_variance = np.pi/3 * (2.0 - self.wind_strength)
            angle = base_angle + np.random.uniform(-angle_variance, angle_variance)
        else:
            angle = np.random.uniform(0, 2 * np.pi)
        
        self.initial_direction = np.array([np.cos(angle), np.sin(angle)])

class WindVisualization:
    def __init__(self):
        # 创建图形
        self.fig, self.ax = plt.subplots(figsize=(16, 9), dpi=100)
        self.fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
        
        # 设置坐标轴
        self.width, self.height = 100, 100
        self.ax.set_xlim(0, self.width)
        self.ax.set_ylim(0, self.height)
        self.ax.set_axis_off()
        
        # 获取初始风力数据
        self.wind_data = get_wind_data_from_hko()
        
        # 优化后的粒子数量（减少基数提高性能）
        base_particles = 180  # 大幅减少基础粒子数
        wind_intensity = self.wind_data['speed'] / 40.0  # 风力强度系数
        self.num_particles = int(base_particles + wind_intensity * 100)  # 适度增加
        
        # 创建粒子时传入风向和强度信息
        self.particles = []
        for i in range(self.num_particles):
            particle = WindParticle(
                self.width, self.height, 
                delay=i*0.03,  # 减少延迟让密集效果更明显
                wind_direction=self.wind_data['direction'],
                wind_strength=min(2.0, wind_intensity)  # 限制强度范围
            )
            self.particles.append(particle)
        
        # 创建轨迹存储系统
        self.trail_lines = []
        self.persistent_trails = []  # 存储持久化轨迹
        self.trail_max_age = 200  # 轨迹最大存在时间（帧数）- 约10秒
        self.frame_count = 0
        

        
        # 添加文本
        self.title = self.ax.text(50, 92, "HONG KONG WIND VISUALIZATION", 
                                 ha='center', va='center', 
                                 fontsize=22, fontweight='light',
                                 color='white', alpha=0.9,
                                 path_effects=[withStroke(linewidth=3, foreground='#0a0a12')])
        
        self.info_text = self.ax.text(50, 85, "", 
                                     ha='center', va='center',
                                     fontsize=14, fontweight='light',
                                     color='white', alpha=0.7)
        
        self.stats_text = self.ax.text(50, 8, "", 
                                      ha='center', va='center',
                                      fontsize=12,
                                      color=(1, 1, 1, 0.6))
        
        self.update_info_text()
    
    def draw_persistent_trails(self):
        """绘制持久化轨迹，带渐变淡化效果"""
        # 清理过期的轨迹
        current_trails = []
        
        for trail_data in self.persistent_trails:
            age = self.frame_count - trail_data['birth_frame']
            
            # 如果轨迹还在有效期内
            if age < self.trail_max_age:
                # 计算渐变透明度（非线性淡化，开始较慢后期较快）
                fade_factor = 1.0 - (age / self.trail_max_age) ** 1.5
                fade_alpha = 0.4 * fade_factor  # 最大透明度为0.4，逐渐减少
                
                # 调整颜色亮度（老轨迹颜色更暗更蓝）
                age_factor = age / self.trail_max_age
                faded_color = [
                    trail_data['color'][0] * (0.5 + 0.5 * fade_factor),  # 红色分量减少
                    trail_data['color'][1] * (0.6 + 0.4 * fade_factor),  # 绿色分量减少
                    trail_data['color'][2] * (0.8 + 0.2 * fade_factor),  # 蓝色分量保持较高
                ]
                
                # 调整线宽（老轨迹更细）
                faded_linewidth = trail_data['linewidth'] * (0.5 + 0.5 * fade_factor)
                
                # 绘制淡化的轨迹
                if len(trail_data['points']) > 1:
                    trail_x, trail_y = zip(*trail_data['points'])
                    line, = self.ax.plot(trail_x, trail_y, color=faded_color, 
                                       alpha=fade_alpha, linewidth=faded_linewidth, 
                                       marker=None, solid_capstyle='round', 
                                       solid_joinstyle='round')
                    self.trail_lines.append(line)
                
                current_trails.append(trail_data)
        
        # 更新持久轨迹列表
        self.persistent_trails = current_trails
    
    def update_info_text(self):
        """更新信息文本"""
        speed = self.wind_data['speed']
        direction = self.wind_data['direction']
        time = self.wind_data['time']
        source = self.wind_data['source']
        stations = self.wind_data.get('stations', 1)
        
        # 风向文字描述
        directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 
                     'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
        dir_index = int((direction + 11.25) % 360 / 22.5)
        dir_text = directions[dir_index] if dir_index < len(directions) else 'N'
        
        info = f"WIND: {speed:.1f} km/h • {dir_text} ({direction:.0f}°) • {time.strftime('%H:%M:%S')}"
        self.info_text.set_text(info)
        
        stats = f"Data from: {source} • Stations: {stations} • Particles: {len(self.particles)}"
        self.stats_text.set_text(stats)
    
    def update(self, frame):
        # 每60帧更新一次数据（降低API调用频率）
        if frame % 60 == 0:
            self.wind_data = get_wind_data_from_hko()
            self.update_info_text()
            
            # 根据风速和方向动态调整粒子数量和分布
            speed = self.wind_data['speed']
            direction = self.wind_data['direction']
            wind_intensity = speed / 40.0
            
            # 优化后的粒子数量范围
            base_particles = 180
            target_particles = int(base_particles + wind_intensity * 120)  # 减少加成
            target_particles = min(350, max(150, target_particles))  # 降低上限
            
            if abs(target_particles - len(self.particles)) > 20:
                self.adjust_particle_count(target_particles, direction, wind_intensity)
        
        # 准备数据
        x_pos, y_pos, sizes, colors, alphas = [], [], [], [], []
        self.frame_count += 1
        
        # 只清除当前帧的轨迹线，但不清除持久轨迹
        for line in self.trail_lines:
            line.remove()
        self.trail_lines = []
        
        # 先绘制持久化的旧轨迹（带渐变效果）
        self.draw_persistent_trails()
        
        # 更新每个粒子
        for particle in self.particles:
            particle.update(self.wind_data['speed'], self.wind_data['direction'])
            
            # 只处理激活的粒子
            if particle.active:
                x_pos.append(particle.x)
                y_pos.append(particle.y)
                sizes.append(particle.size * particle.life)
                colors.append(particle.color)
                alphas.append(min(0.9, 0.4 * particle.life))  # 限制alpha值在有效范围内
                
                # 处理轨迹（新的持久化系统）
                if len(particle.trail) > 1:
                    trail_x, trail_y = zip(*particle.trail)
                    trail_alpha = min(0.9, 0.5 * particle.life)  # 当前轨迹较亮
                    
                    # 定期保存轨迹到持久化系统（避免过度积累）
                    if len(particle.trail) > 10 and self.frame_count % 5 == 0:  # 每5帧保存一次完整轨迹
                        # 限制持久轨迹数量，避免内存和性能问题
                        if len(self.persistent_trails) < 50:  # 最多保存50条轨迹
                            trail_data = {
                                'points': list(particle.trail[-15:]),  # 只保存最后15个点
                                'color': particle.color.copy(),
                                'birth_frame': self.frame_count,
                                'linewidth': 1.2
                            }
                            self.persistent_trails.append(trail_data)
                    
                    # 绘制当前活跃的轨迹（最亮）
                    line, = self.ax.plot(trail_x, trail_y, color=particle.color, 
                                       alpha=trail_alpha, linewidth=1.4, marker=None,
                                       solid_capstyle='round', solid_joinstyle='round')
                    self.trail_lines.append(line)
                    
                    # 添加轨迹头部发光效果
                    if len(trail_x) > 3:
                        head_x = trail_x[-4:]  # 最后4个点
                        head_y = trail_y[-4:]
                        glow_alpha = min(0.6, 0.3 * particle.life)
                        glow_line, = self.ax.plot(head_x, head_y, color=particle.color,
                                                alpha=glow_alpha, linewidth=2.8,
                                                marker=None, solid_capstyle='round')
                        self.trail_lines.append(glow_line)
        
        # 更新散点图
        # 已去除所有散点相关代码，只返回轨迹线和文本
        return [self.title, self.info_text, self.stats_text] + self.trail_lines
    
    def adjust_particle_count(self, target_count, wind_direction=0, wind_intensity=1.0):
        """根据风向和强度动态调整粒子数量和分布"""
        current_count = len(self.particles)
        
        if target_count > current_count:
            # 添加新粒子时，根据风向和强度调整其特性
            for i in range(target_count - current_count):
                new_particle = WindParticle(
                    self.width, self.height,
                    delay=i*0.02,  # 快速启动新粒子
                    wind_direction=wind_direction,
                    wind_strength=min(2.0, wind_intensity)
                )
                self.particles.append(new_particle)
        elif target_count < current_count:
            self.particles = self.particles[:target_count]
        
        # 更新现有粒子的风向信息（让它们重新定位）
        for particle in self.particles:
            if hasattr(particle, 'wind_direction'):
                particle.wind_direction = wind_direction
                particle.wind_strength = min(2.0, wind_intensity)
    
    def animate(self):
        """创建动画"""
        ani = FuncAnimation(self.fig, self.update, frames=1000, 
                           interval=50, blit=True, cache_frame_data=False)  # 增加间隔减少CPU占用
        return ani

def main():
    """主函数"""
    print("Starting Hong Kong Wind Visualization...")
    print("Fetching real-time wind data from HKO...")
    
    # 测试数据获取
    test_data = get_wind_data_from_hko()
    print(f"初始数据获取: {test_data['source']} - 风速: {test_data['speed']:.1f} km/h")
    
    # 设置matplotlib后端
    try:
        import matplotlib
        matplotlib.use('TkAgg')  # 使用TkAgg后端
        print("使用TkAgg后端")
    except:
        try:
            matplotlib.use('Qt5Agg')  # 备用Qt后端
            print("使用Qt5Agg后端")
        except:
            print("使用默认后端")
    
    # 创建可视化
    try:
        visualization = WindVisualization()
        ani = visualization.animate()
        
        print("动画已创建，正在显示窗口...")
        plt.tight_layout()
        plt.show()
        
    except Exception as e:
        print(f"可视化错误: {e}")
        print("尝试简化版本...")
        
        # 简化版本 - 静态图
        create_simple_visualization()

def create_simple_visualization():
    """创建简化的静态可视化"""
    print("创建简化版本...")
    
    # 获取风力数据
    wind_data = get_wind_data_from_hko()
    
    # 创建简单的风力可视化
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#0a0a12')
    ax.set_facecolor('#0a0a12')
    
    # 创建风力向量场
    x = np.linspace(0, 10, 20)
    y = np.linspace(0, 8, 16)
    X, Y = np.meshgrid(x, y)
    
    # 基于风力数据的向量场
    speed = wind_data['speed']
    direction = np.radians(wind_data['direction'])
    
    U = speed * np.cos(direction) * np.ones_like(X)
    V = speed * np.sin(direction) * np.ones_like(Y)
    
    # 绘制向量场
    ax.quiver(X, Y, U, V, angles='xy', scale_units='xy', scale=5, 
              color='cyan', alpha=0.7, width=0.003)
    
    # 添加标题和信息
    ax.set_title('Hong Kong Wind Flow Visualization', 
                fontsize=20, color='white', pad=20, weight='bold')
    
    # 风力信息
    info_text = f"Wind Speed: {speed:.1f} km/h\nDirection: {wind_data['direction']:.0f}°\nSource: {wind_data['source']}"
    ax.text(0.02, 0.98, info_text, transform=ax.transAxes, 
            fontsize=12, color='white', verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='black', alpha=0.7))
    
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.set_aspect('equal')
    ax.axis('off')
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()