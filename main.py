# main.py
import pygame
import json
import os
import sys
from settings import *
from sprites import Player, Bullet, Enemy

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("星际清道夫 - Alien Shooter")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        
        # 修复了字体报错问题，使用系统默认字体
        self.font_name = pygame.font.get_default_font() 
        
        self.load_high_score()
        self.reset_game()

    def load_high_score(self):
        self.high_score = 0
        if os.path.exists(SCORE_FILE):
            try:
                with open(SCORE_FILE, 'r') as f:
                    self.high_score = json.load(f).get("high_score", 0)
            except:
                pass

    def save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            with open(SCORE_FILE, 'w') as f:
                json.dump({"high_score": self.high_score}, f)

    def reset_game(self):
        """重置所有游戏数据，准备新的一局"""
        self.score = 0
        self.level = 1
        self.lives = 3
        
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        
        self.player = Player()
        self.all_sprites.add(self.player)
        self.spawn_enemies(4)  # 初始数量改为 4 个，降低前期难度

    def spawn_enemies(self, count):
        for i in range(count):
            e = Enemy(self.level)
            self.all_sprites.add(e)
            self.enemies.add(e)

    def draw_text(self, surf, text, size, x, y, align="center"):
        font = pygame.font.Font(self.font_name, size)
        text_surface = font.render(text, True, WHITE)
        text_rect = text_surface.get_rect()
        if align == "center":
            text_rect.midtop = (x, y)
        elif align == "right":
            text_rect.topright = (x, y)
        elif align == "left":
            text_rect.topleft = (x, y)
        surf.blit(text_surface, text_rect)

    def show_game_over_screen(self):
        """显示游戏结束画面并等待玩家重新开始"""
        self.screen.fill(BLACK)
        self.draw_text(self.screen, "GAME OVER", 64, WIDTH // 2, HEIGHT // 4)
        self.draw_text(self.screen, f"Final Score: {self.score}", 30, WIDTH // 2, HEIGHT // 2)
        self.draw_text(self.screen, "Press ANY KEY to Restart", 24, WIDTH // 2, HEIGHT * 3 // 4)
        pygame.display.flip()

        # 稍微等待一下，清空事件队列，防止玩家正在打字或射击时误触直接跳过
        pygame.time.wait(500)
        pygame.event.clear()
        
        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                # 如果点右上角X号，彻底退出
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                # 如果按下了键盘上的任意键，结束等待，准备重新开始
                if event.type == pygame.KEYDOWN:
                    waiting = False

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            
            # 1. 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE]:
                self.player.shoot(self.all_sprites, self.bullets)

            # 2. 状态更新
            self.all_sprites.update()

            # 碰撞检测：子弹和外星人
            hits = pygame.sprite.groupcollide(self.enemies, self.bullets, True, True)
            for hit in hits:
                self.score += hit.score_val
                self.spawn_enemies(1)
                
                # 升级机制
                new_level = (self.score // 500) + 1
                if new_level > self.level:
                    self.level = new_level
                    self.spawn_enemies(1) # 升级增加的敌人数量改为了1

            # 碰撞检测：外星人和飞船（或掉出屏幕）
            for enemy in self.enemies:
                if enemy.rect.bottom > HEIGHT or pygame.sprite.collide_rect(enemy, self.player):
                    self.lives -= 1
                    enemy.kill()
                    self.spawn_enemies(1)
                    
                    if self.lives <= 0:
                        self.save_high_score()          # 1. 先保存最高分
                        self.show_game_over_screen()    # 2. 卡在这里，显示死亡画面等待按键
                        self.reset_game()               # 3. 玩家按键后，重置游戏数据，进入下一局循环

            # 3. 画面渲染
            self.screen.fill(BLACK)
            self.all_sprites.draw(self.screen)
            
            # UI 渲染
            self.draw_text(self.screen, f"Lives: {self.lives}", 20, 10, 10, align="left")
            self.draw_text(self.screen, f"HIGH SCORE: {max(self.score, self.high_score)}", 20, WIDTH // 2, 10)
            self.draw_text(self.screen, f"Score: {self.score}", 20, WIDTH - 10, 10, align="right")
            self.draw_text(self.screen, f"Level: {self.level}", 20, WIDTH - 10, 35, align="right")

            pygame.display.flip()

        pygame.quit()
        sys.exit()
        
if __name__ == "__main__":
    game = Game()
    game.run()