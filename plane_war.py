import pygame
import random
import sys

# ========== 初始化 ==========
pygame.init()
WIDTH, HEIGHT = 480, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("✈️ 飞机大战")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
font_small = pygame.font.Font(None, 24)

# ========== 颜色 ==========
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (180, 0, 255)
SKY_BLUE = (30, 30, 80)

# ========== 玩家飞机 ==========
class Player:
    def __init__(self):
        self.width = 50
        self.height = 40
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 100
        self.speed = 5
        self.hp = 5
        self.max_hp = 5
        self.shoot_cooldown = 0
        self.shoot_delay = 15
        self.power = 1  # 火力等级

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed

        # 边界限制
        self.x = max(0, min(self.x, WIDTH - self.width))
        self.y = max(0, min(self.y, HEIGHT - self.height))

        # 射击冷却
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def shoot(self):
        if self.shoot_cooldown == 0:
            self.shoot_cooldown = self.shoot_delay
            bullets = []
            if self.power == 1:
                bullets.append(Bullet(self.x + self.width // 2 - 2, self.y))
            elif self.power == 2:
                bullets.append(Bullet(self.x + 5, self.y + 15))
                bullets.append(Bullet(self.x + self.width - 9, self.y + 15))
            else:
                bullets.append(Bullet(self.x + self.width // 2 - 2, self.y))
                bullets.append(Bullet(self.x + 2, self.y + 15))
                bullets.append(Bullet(self.x + self.width - 6, self.y + 15))
            return bullets
        return []

    def draw(self):
        # 机身
        points = [
            (self.x + self.width // 2, self.y),                    # 机头
            (self.x + 5, self.y + 25),                              # 左翼
            (self.x + 15, self.y + 15),                             # 左引擎
            (self.x + 20, self.y + 35),                             # 左下
            (self.x + self.width // 2 - 5, self.y + 30),           # 中间下
            (self.x + self.width // 2 + 5, self.y + 30),           # 中间下
            (self.x + self.width - 20, self.y + 35),               # 右下
            (self.x + self.width - 15, self.y + 15),               # 右引擎
            (self.x + self.width - 5, self.y + 25),                 # 右翼
        ]
        pygame.draw.polygon(screen, BLUE, points)
        # 驾驶舱
        pygame.draw.circle(screen, WHITE, (self.x + self.width // 2, self.y + 12), 5)
        # 生命值
        hp_text = font_small.render(f"❤️ {self.hp}", True, RED)
        screen.blit(hp_text, (10, 10))

    def get_rect(self):
        return pygame.Rect(self.x + 5, self.y, self.width - 10, self.height)


# ========== 子弹 ==========
class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 4
        self.height = 12
        self.speed = 10

    def update(self):
        self.y -= self.speed

    def draw(self):
        pygame.draw.rect(screen, YELLOW, (self.x, self.y, self.width, self.height))

    def off_screen(self):
        return self.y < -self.height

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


# ========== 敌机 ==========
class Enemy:
    def __init__(self, enemy_type="basic"):
        self.type = enemy_type

        if enemy_type == "basic":
            self.width = 40
            self.height = 30
            self.hp = 1
            self.speed = random.uniform(1, 3)
            self.score = 10
            self.color = RED
        elif enemy_type == "tough":
            self.width = 50
            self.height = 40
            self.hp = 3
            self.speed = random.uniform(0.5, 1.5)
            self.score = 30
            self.color = PURPLE
        else:  # boss
            self.width = 80
            self.height = 60
            self.hp = 20
            self.speed = 1
            self.score = 100
            self.color = ORANGE

        self.x = random.randint(0, WIDTH - self.width)
        self.y = -self.height
        self.shoot_delay = random.randint(60, 120)
        self.shoot_cooldown = random.randint(0, 60)
        self.move_counter = 0
        self.move_dir = random.choice([-1, 1])

    def update(self):
        self.y += self.speed
        self.move_counter += 1

        # 左右飘移
        if self.move_counter > 30:
            self.move_dir *= -1
            self.move_counter = 0
        self.x += self.move_dir * 0.5
        self.x = max(0, min(self.x, WIDTH - self.width))

        # 射击冷却
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def shoot(self):
        if self.shoot_cooldown == 0:
            self.shoot_cooldown = self.shoot_delay
            return EnemyBullet(self.x + self.width // 2 - 2, self.y + self.height)
        return []

    def draw(self):
        # 机身
        points = [
            (self.x + self.width // 2, self.y + self.height),      # 机尾
            (self.x + 5, self.y + 10),                              # 左翼
            (self.x + 15, self.y + 5),                               # 左
            (self.x + self.width - 15, self.y + 5),                  # 右
            (self.x + self.width - 5, self.y + 10),                  # 右翼
        ]
        pygame.draw.polygon(screen, self.color, points)
        # 驾驶舱（敌机）
        pygame.draw.circle(screen, YELLOW, (self.x + self.width // 2, self.y + 15), 4)

    def get_rect(self):
        return pygame.Rect(self.x + 5, self.y, self.width - 10, self.height)

    def off_screen(self):
        return self.y > HEIGHT + 50


# ========== 敌方子弹 ==========
class EnemyBullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 4
        self.height = 8
        self.speed = 5

    def update(self):
        self.y += self.speed

    def draw(self):
        pygame.draw.rect(screen, RED, (self.x, self.y, self.width, self.height))

    def off_screen(self):
        return self.y > HEIGHT

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


# ========== 道具 ==========
class PowerUp:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        self.speed = 2
        self.type = random.choice(["power", "heal"])

    def update(self):
        self.y += self.speed

    def draw(self):
        if self.type == "power":
            pygame.draw.rect(screen, GREEN, (self.x, self.y, self.width, self.height))
            text = font_small.render("P", True, WHITE)
            screen.blit(text, (self.x + 5, self.y + 1))
        else:
            pygame.draw.rect(screen, YELLOW, (self.x, self.y, self.width, self.height))
            text = font_small.render("+", True, WHITE)
            screen.blit(text, (self.x + 6, self.y + 1))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def off_screen(self):
        return self.y > HEIGHT


# ========== 粒子效果 ==========
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.color = color
        self.size = random.randint(2, 6)
        self.life = 30

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.1)

    def draw(self):
        if self.life > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.size))

    def dead(self):
        return self.life <= 0


# ========== 游戏主循环 ==========
def game_loop():
    player = Player()
    bullets = []
    enemies = []
    enemy_bullets = []
    powerups = []
    particles = []

    score = 0
    level = 1
    enemy_spawn_delay = 60
    enemy_spawn_counter = 0
    boss_spawned = False

    running = True
    game_over = False
    paused = False

    # 背景星星
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3)) for _ in range(50)]

    while running:
        clock.tick(60)

        # ---- 事件处理 ----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_p and not game_over:
                    paused = not paused
                if event.key == pygame.K_SPACE and game_over:
                    return True  # 重新开始
                if event.key == pygame.K_q and game_over:
                    return False  # 退出

        if paused:
            # 暂停画面
            screen.fill(SKY_BLUE)
            pause_text = font.render("⏸️ 暂停", True, WHITE)
            screen.blit(pause_text, (WIDTH//2 - 60, HEIGHT//2 - 20))
            hint_text = font_small.render("按 P 继续", True, WHITE)
            screen.blit(hint_text, (WIDTH//2 - 50, HEIGHT//2 + 20))
            pygame.display.flip()
            continue

        if game_over:
            # 游戏结束画面
            screen.fill(SKY_BLUE)
            over_text = font.render("💥 游戏结束", True, RED)
            screen.blit(over_text, (WIDTH//2 - 80, HEIGHT//2 - 60))
            score_text = font.render(f"得分: {score}", True, WHITE)
            screen.blit(score_text, (WIDTH//2 - 60, HEIGHT//2 - 10))
            level_text = font_small.render(f"到达关卡: {level}", True, WHITE)
            screen.blit(level_text, (WIDTH//2 - 60, HEIGHT//2 + 30))
            restart_text = font_small.render("按 空格键 重新开始  |  按 Q 退出", True, WHITE)
            screen.blit(restart_text, (WIDTH//2 - 150, HEIGHT//2 + 70))
            pygame.display.flip()
            continue

        # ---- 玩家输入 ----
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] or keys[pygame.K_j]:
            new_bullets = player.shoot()
            bullets.extend(new_bullets)

        player.update(keys)

        # ---- 生成敌人 ----
        enemy_spawn_counter += 1
        spawn_rate = max(20, enemy_spawn_delay - level * 3)

        if enemy_spawn_counter >= spawn_rate:
            enemy_spawn_counter = 0

            # 每 5 关出 Boss
            if level % 5 == 0 and not boss_spawned:
                enemies.append(Enemy("boss"))
                boss_spawned = True
            else:
                # 随机生成普通或精英敌人
                if random.random() < 0.2 + level * 0.02:
                    enemies.append(Enemy("tough"))
                else:
                    enemies.append(Enemy("basic"))

        # ---- 更新子弹 ----
        for bullet in bullets[:]:
            bullet.update()
            if bullet.off_screen():
                bullets.remove(bullet)

        # ---- 更新敌人 ----
        for enemy in enemies[:]:
            enemy.update()
            # 敌人射击
            e_bullets = enemy.shoot()
            enemy_bullets.extend(e_bullets)

            if enemy.off_screen():
                enemies.remove(enemy)
                continue

            # 碰撞检测：子弹 vs 敌人
            for bullet in bullets[:]:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    enemy.hp -= 1
                    if bullet in bullets:
                        bullets.remove(bullet)
                    # 粒子效果
                    for _ in range(5):
                        particles.append(Particle(enemy.x + enemy.width//2, enemy.y + enemy.height//2, YELLOW))

                    if enemy.hp <= 0:
                        score += enemy.score
                        # 爆炸粒子
                        for _ in range(15):
                            particles.append(Particle(enemy.x + enemy.width//2, enemy.y + enemy.height//2, enemy.color))
                        enemies.remove(enemy)

                        # 掉落道具
                        if random.random() < 0.15:
                            powerups.append(PowerUp(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2))
                        break

            # 碰撞检测：玩家 vs 敌人
            if player.get_rect().colliderect(enemy.get_rect()):
                player.hp -= 1
                for _ in range(20):
                    particles.append(Particle(player.x + player.width//2, player.y + player.height//2, RED))
                enemies.remove(enemy)
                if player.hp <= 0:
                    game_over = True

        # ---- 更新敌方子弹 ----
        for bullet in enemy_bullets[:]:
            bullet.update()
            if bullet.off_screen():
                enemy_bullets.remove(bullet)
                continue
            # 碰撞：敌方子弹 vs 玩家
            if player.get_rect().colliderect(bullet.get_rect()):
                player.hp -= 1
                enemy_bullets.remove(bullet)
                for _ in range(10):
                    particles.append(Particle(player.x + player.width//2, player.y + player.height//2, RED))
                if player.hp <= 0:
                    game_over = True

        # ---- 更新道具 ----
        for pu in powerups[:]:
            pu.update()
            if pu.off_screen():
                powerups.remove(pu)
                continue
            if player.get_rect().colliderect(pu.get_rect()):
                if pu.type == "power":
                    player.power = min(3, player.power + 1)
                else:
                    player.hp = min(player.max_hp, player.hp + 2)
                powerups.remove(pu)

        # ---- 更新粒子 ----
        for p in particles[:]:
            p.update()
            if p.dead():
                particles.remove(p)

        # ---- 检查升级关卡 ----
        if score > level * 500 and level < 20:
            level += 1
            if level % 5 != 0:
                boss_spawned = False

        # ---- 绘制画面 ----
        screen.fill(SKY_BLUE)

        # 星星背景
        for sx, sy, size in stars:
            sy += 1
            if sy > HEIGHT:
                sy = 0
                sx = random.randint(0, WIDTH)
            pygame.draw.circle(screen, WHITE, (sx, sy), size)

        # 游戏对象
        for p in particles:
            p.draw()
        for pu in powerups:
            pu.draw()
        for bullet in bullets:
            bullet.draw()
        for e_bullet in enemy_bullets:
            e_bullet.draw()
        for enemy in enemies:
            enemy.draw()
        player.draw()

        # ---- HUD ----
        score_text = font.render(f"分数: {score}", True, WHITE)
        screen.blit(score_text, (WIDTH - 150, 10))
        level_text = font_small.render(f"关卡: {level}", True, WHITE)
        screen.blit(level_text, (WIDTH - 150, 45))
        power_text = font_small.render(f"火力: {'★' * player.power}", True, GREEN)
        screen.blit(power_text, (10, 35))

        # 生命值条
        for i in range(player.max_hp):
            if i < player.hp:
                pygame.draw.rect(screen, RED, (10 + i * 25, 55, 20, 8))
            else:
                pygame.draw.rect(screen, (100, 0, 0), (10 + i * 25, 55, 20, 8))

        # 操作提示
        if level == 1 and score == 0:
            op_text = font_small.render("方向键/WASD移动  空格/J射击  P暂停", True, WHITE)
            screen.blit(op_text, (WIDTH//2 - 170, HEIGHT - 30))

        pygame.display.flip()

    return False


# ========== 主菜单 ==========
def main_menu():
    while True:
        screen.fill(SKY_BLUE)

        # 标题
        title = pygame.font.Font(None, 64).render("✈️ 飞机大战", True, WHITE)
        screen.blit(title, (WIDTH//2 - 140, HEIGHT//3 - 50))

        subtitle = font.render("按 空格键 开始游戏", True, YELLOW)
        screen.blit(subtitle, (WIDTH//2 - 120, HEIGHT//2))

        hint1 = font_small.render("方向键/WASD - 移动", True, WHITE)
        screen.blit(hint1, (WIDTH//2 - 80, HEIGHT//2 + 50))
        hint2 = font_small.render("空格/J - 射击  |  P - 暂停", True, WHITE)
        screen.blit(hint2, (WIDTH//2 - 100, HEIGHT//2 + 80))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
                if event.key == pygame.K_ESCAPE:
                    return False


# ========== 运行游戏 ==========
if __name__ == "__main__":
    while True:
        if not main_menu():
            break
        if not game_loop():
            break

    pygame.quit()
    sys.exit()