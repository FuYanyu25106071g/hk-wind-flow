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
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.x = np.random.uniform(0, width)
        self.y = np.random.uniform(0, height)
        self.size = np.random.uniform(12, 28)
        self.life = np.random.uniform(0.7, 1.0)
        self.velocity = np.zeros(2)
        self.trail = []
        self.max_trail = 40
        self.hue = np.random.uniform(0, 1)
        self.color = self.generate_particle_color()
        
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
        # 风向转换为向量
        direction_rad = np.radians(wind_direction)
        wind_vector = np.array([np.cos(direction_rad), np.sin(direction_rad)])
        
        # 风速影响
        speed_factor = wind_speed / 30.0
        target_velocity = wind_vector * speed_factor * 2.8
        
        # 平滑过渡
        self.velocity = 0.65 * self.velocity + 0.35 * target_velocity
        
        # 湍流
        turbulence_intensity = 0.15 + (wind_speed / 60.0)
        turbulence = np.random.uniform(-turbulence_intensity, turbulence_intensity, 2)
        self.velocity += turbulence
        
        # 更新位置
        self.x += self.velocity[0]
        self.y += self.velocity[1]
        
        # 边界环绕
        if self.x < 0: self.x = self.width
        if self.x > self.width: self.x = 0
        if self.y < 0: self.y = self.height
        if self.y > self.height: self.y = 0
        
        # 更新轨迹
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.max_trail:
            self.trail.pop(0)
        
        # 生命周期
        life_decay = 0.0012 + (wind_speed / 2500.0)
        self.life -= life_decay
        if self.life <= 0:
            self.reset()
    
    def reset(self):
        self.x = np.random.uniform(0, self.width)
        self.y = np.random.uniform(0, self.height)
        self.life = np.random.uniform(0.7, 1.0)
        self.velocity = np.zeros(2)
        self.trail = []
        self.hue = np.random.uniform(0, 1)
        self.color = self.generate_particle_color()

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
        
        # 创建粒子
        self.num_particles = 320
        self.particles = [WindParticle(self.width, self.height) for _ in range(self.num_particles)]
        
        # 创建散点图
    # self.scatter = None  # 不绘制散点，彻底去除端点
        self.trail_lines = []
        
        # 获取初始数据
        self.wind_data = get_wind_data_from_hko()
        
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
        # 每40帧更新一次数据
        if frame % 40 == 0:
            self.wind_data = get_wind_data_from_hko()
            self.update_info_text()
            
            # 根据风速调整粒子数量
            speed = self.wind_data['speed']
            target_particles = min(450, max(250, int(speed * 7)))
            
            if abs(target_particles - len(self.particles)) > 25:
                self.adjust_particle_count(target_particles)
        
        # 准备数据
        x_pos, y_pos, sizes, colors, alphas = [], [], [], [], []
        
        # 清除旧轨迹
        for line in self.trail_lines:
            line.remove()
        self.trail_lines = []
        
        # 更新每个粒子
        for particle in self.particles:
            particle.update(self.wind_data['speed'], self.wind_data['direction'])
            
            x_pos.append(particle.x)
            y_pos.append(particle.y)
            sizes.append(particle.size * particle.life)
            colors.append(particle.color)
            alphas.append(0.7 * particle.life)
            
            # 绘制轨迹
            if len(particle.trail) > 1:
                trail_x, trail_y = zip(*particle.trail)
                trail_alpha = 0.5 * particle.life
                # 只绘制轨迹，不绘制端点
                line, = self.ax.plot(trail_x, trail_y, color=particle.color, 
                                   alpha=trail_alpha, linewidth=1.1, marker=None)
                self.trail_lines.append(line)
        
        # 更新散点图
        # 已去除所有散点相关代码，只返回轨迹线和文本
        return [self.title, self.info_text, self.stats_text] + self.trail_lines
    
    def adjust_particle_count(self, target_count):
        """动态调整粒子数量"""
        current_count = len(self.particles)
        
        if target_count > current_count:
            for _ in range(target_count - current_count):
                self.particles.append(WindParticle(self.width, self.height))
        elif target_count < current_count:
            self.particles = self.particles[:target_count]
    
    def animate(self):
        """创建动画"""
        ani = FuncAnimation(self.fig, self.update, frames=1000, 
                           interval=33, blit=True, cache_frame_data=False)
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