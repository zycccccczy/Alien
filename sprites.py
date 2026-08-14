# sprites.py
import pygame
import random
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # 开启 SRCALPHA 允许透明背景
        self.image = pygame.Surface((50, 45), pygame.SRCALPHA)
        
        # --- 绘制生动的飞船 ---
        # 1. 绘制主机翼 (深绿色)
        pygame.draw.polygon(self.image, (34, 139, 34), [(25, 0), (0, 35), (25, 25), (50, 35)])
        # 2. 绘制机身 (亮绿色)
        pygame.draw.polygon(self.image, (0, 255, 127), [(25, 0), (15, 35), (25, 30), (35, 35)])
        # 3. 绘制驾驶舱玻璃 (亮蓝色)
        pygame.draw.ellipse(self.image, (0, 255, 255), (21, 10, 8, 15))
        # 4. 绘制引擎喷射口 (灰色)
        pygame.draw.rect(self.image, (150, 150, 150), (20, 33, 10, 6))
        # 5. 绘制喷射火焰 (橙黄色)
        pygame.draw.polygon(self.image, (255, 165, 0), [(20, 39), (30, 39), (25, 45)])
        
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0
        
        # 射击控制
        self.last_shot = pygame.time.get_ticks()
        self.shoot_delay = 250 # 毫秒

    def update(self):
        self.speedx = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.speedx = -10  # 已经为你调快了速度
        if keys[pygame.K_RIGHT]:
            self.speedx = 10

        self.rect.x += self.speedx

        # 边界检测
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0

    def shoot(self, all_sprites, bullets):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            bullet = Bullet(self.rect.centerx, self.rect.top)
            all_sprites.add(bullet)
            bullets.add(bullet)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # 绘制发光的激光束
        self.image = pygame.Surface((6, 20), pygame.SRCALPHA)
        # 激光外圈光晕 (暗黄)
        pygame.draw.rect(self.image, (200, 150, 0), (0, 0, 6, 20), border_radius=3)
        # 激光高光中心 (纯白亮黄)
        pygame.draw.rect(self.image, (255, 255, 200), (1, 2, 4, 16), border_radius=2)
        
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.centerx = x
        self.speedy = -10

    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self, level):
        super().__init__()
        rand_val = random.randint(1, 100)
        if rand_val <= 15:  # 15% 红色精英
            self.color = RED
            self.score_val = 100
            size = (26, 26)
        elif rand_val <= 45: # 30% 黄色中锋
            self.color = YELLOW
            self.score_val = 50
            size = (36, 36)
        else:                # 55% 白色杂兵
            self.color = (220, 220, 220) # 稍微暗一点的白，更有质感
            self.score_val = 10
            size = (46, 46)

        self.image = pygame.Surface(size, pygame.SRCALPHA)
        w, h = size
        
        # --- 绘制生动的飞碟 (UFO) ---
        # 1. 顶部半透明驾驶罩 (淡蓝色)
        pygame.draw.ellipse(self.image, (173, 216, 230), (w*0.25, h*0.1, w*0.5, h*0.5))
        # 2. 飞碟底盘 (根据外星人等级分配颜色)
        pygame.draw.ellipse(self.image, self.color, (0, h*0.4, w, h*0.45))
        # 3. 飞碟底盘阴影/金属质感 (深灰色)
        pygame.draw.ellipse(self.image, (100, 100, 100), (w*0.1, h*0.55, w*0.8, h*0.25))
        # 4. 飞碟底部的三个小灯 (黑色)
        pygame.draw.circle(self.image, (0, 0, 0), (w*0.3, h*0.65), max(1, int(w*0.06)))
        pygame.draw.circle(self.image, (0, 0, 0), (w*0.5, h*0.7), max(1, int(w*0.06)))
        pygame.draw.circle(self.image, (0, 0, 0), (w*0.7, h*0.65), max(1, int(w*0.06)))

        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(0, WIDTH - self.rect.width)
        
        # 修复小数坐标精度问题
        self.true_y = float(random.randrange(-100, -40))
        self.rect.y = int(self.true_y)
        
        base_speed = random.randrange(2, 4)
        self.speedy = base_speed + (level * 0.3)

    def update(self):
        self.true_y += self.speedy
        self.rect.y = int(self.true_y)