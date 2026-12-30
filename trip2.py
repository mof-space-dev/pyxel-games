import pyxel
import random
import math

# 星の数
NUM_STARS = 128

# Vectrex風カラー
BG = 0
DIM = 3     # 暗い緑(遠景・影)
BRIGHT = 11 # 明るい緑(手前・本体)

class App:
    def __init__(self):
        pyxel.init(256, 256, title="STAR TRIP")
        pyxel.load("startrip.pyxres")
        self.scene = "title" # シーン切り替え 最初タイトル
        self.rx = 128 - 8 # 自機x座標
        self.ry = 200 - 8 # 自機y座標
        self.init_stars()
        self.warp_speed = 4
        self.warping = False # 加速中フラグ
        self.game_start_frame = 0 # シーンが切り替わった瞬間を記録
        
        self.turn = 1 # ターン制
        # 敵座標 x y z dx dy
        self.enemies = [
            [20, -30, 64, 0, 0],
            [30, -30, 64, 0, 0],
            [40, -30, 64, 0, 0],
            [50, -30, 64, 0, 0],
        ]
        self.elapsed = 0
        self.enemy2_x = 0 # 3d空間のx(中央=0)
        self.enemy2_y = -30 # 3d空間のy(上)
        self.enemy2_z = 100 # 奥行き(大きいほど遠い)
        self.rush_timer = 0 # 突進開始までのカウントダウンタイマー
        self.enemy2_rush = False # 突進フラグ
        self.enemy2_gone = False # ●が消えたフラグ
        self.gone_frame = 0 # ●が消えた瞬間を記録
        
        self.missiles = [] # ミサイルリスト
        self.missile_fired = False
        self.flash_timer = 0
        self.flash_timer2 = 0
        
        self.player_missile_fired = False # 自機のミサイルの発射フラグ
        self.enemy_missile_hit = False # 敵ミサイルが当たったことがあるか
        self.player_missiles = [] # 自機ミサイルリスト
        self.player_missile_hit = False
        
        # Boss
        self.boss_appear_timer = 0 # 出現点滅タイマー
        self.boss_visible = False
        self.boss_visible_frame = 0 # ボスが出現した瞬間を記録
        self.boss_shot_count = 0 # 何発撃ったか
        self.boss_missiles = [] # ボスミサイルリスト
        self.boss_hp = 3 # ボスの体力
        self.boss_flash_timer = 0 # フラッシュタイマー
        
        
        self.player_shot_count = 0
        self.player_shot_timer = 0 # 発射間隔タイマー
        self.player_missiles2 = [] # ３発ミサイルリスト
        self.player_damage_timer = 0
        
        # ブーメラン
        self.boomerang_x = 80 # ボスの左肩あたり
        self.boomerang_y = 64 # ボスのy座標
        self.boomerang_active = False # 発動フラグ
        self.boomerang_count = 0 # 何発目か
        self.boomerang_timer = 0 # ブーメラン発動タイマー
        
        # ビッグミサイル
        self.big_missile_x = 80
        self.big_missile_y = 64           # ボスのy座標
        self.big_missile_active = False   # 発動フラグ
        self.big_missile_fired = False    # 発射済みフラグ
        self.big_missile_jitter = False   # ジジジフラグ
        self.big_missile_jitter_timer = 0 # ジジジタイマー
        
        self.big_missile_hit_timer = 0
        
        # 第２攻撃フェーズ(自機)
        self.attack2_timer = 0      # 3発発射前の待機タイマー
        self.attack2_shot_count = 0 # 何発撃ったか
        self.attack2_shot_timer = 0 # 発射間隔タイマー
        self.attack2_missiles = []  # ミサイルリスト
        self.attack2_flash_timer= 0 # 1発目命中点滅タイマー
        self.attack2_fired = False  # 発射済みフラグ
        
        # スペシャルミサイル(自機)
        self.special_missiles = []         # ミサイルリスト
        self.special_timer = 0             # 発射前2秒待機タイマー
        self.special_shot_count = 0        # 何発撃ったか(0-9)
        self.special_shot_timer = 0        # 発射間隔タイマー(%3で連射)
        self.special_missile_fired = False # 9発撃ち終わったフラグ
        self.special_flash_timer = 0       # 点滅専用タイマー
        self.special_flash_done = False    # 点滅済みフラグ
        
        # ファイナルミサイル(自機)
        self.final_missile_jitter = False    # チャージ中フラグ(ジジジ)
        self.final_missile_jitter_timer = 0  # チャージ時間タイマー
        self.final_missile_active = False    # ビーム発射中フラグ
        self.final_missile_timer = 0         # ビーム表示時間タイマー
        self.final_missile_hit = False       # 命中済みフラグ
        
        self.boss_dodge_x = 0                # タメ－ジ中のボスの左右の揺れ量
        
        self.boss_exploding = False          # ボス爆発フラグ
        self.explosion_timer = 0             # 爆発演出タイマー
        
        # エンディング
        self.ending_start_frame = 0          # エンディングが始まった瞬間のフレームを記録
        self.player_scale = 1.0              # 自機の縮小率(1.0が通常、小さくしてく)
        
        self.title_start_frame = 0           # タイトルに切り替わったその瞬間を記録
        
        # sound
        self.warning_sound_playing = False   # サイレンが再生中かどうか
        self.warning_sound_done = False      # サイレンの再生サイクルがもう終わったかどうか
        self.boss_bgm_playing = False        # ボス戦BGM
        
        pyxel.run(self.update, self.draw)
    
    def init_stars(self):
        self.stars = []
        for _ in range(NUM_STARS):
            self.stars.append(self.new_star())
    
    def new_star(self):
        return [
          random.uniform(-128, 128),  # x
          random.uniform(-128, 128),  # y
          random.uniform(1, 256),     # z (奥行き)
        ]
    
    def update(self):
        for star in self.stars:
            star[2] -= self.warp_speed
            if star[2] <= 0:
              star[:] = self.new_star()
              star[2] = 256  # 遠くからリセット
        
        # シーン管理
        if self.scene == "title":
            if pyxel.frame_count - self.title_start_frame > 90:
                self.scene = "game"
                self.game_start_frame = pyxel.frame_count
                pyxel.play(0, 0)
        elif self.scene == "game":
            self.elapsed = pyxel.frame_count - self.game_start_frame
            if self.elapsed > 120:
                # 敵の移動
                for enemy in self.enemies:
                   target_x = (self.rx + 8 - 128) / 128 * enemy[2]
                   target_y = (self.ry + 8 - 128) / 128 * enemy[2] * 2
                   enemy[0] += (target_x - enemy[0]) * 0.05
                   enemy[1] += (target_y - enemy[1]) * 0.05
                   enemy[2] -= 3
                
                all_out = all(
                    enemy[2] <= 0
                    for enemy in self.enemies
                )
                
                if all_out:
                    self.turn += 1
                    if self.turn  <= 4:
                        if self.turn % 2 == 1:
                            self.enemies = [
                                [20, -30, 64, 0, 0],
                                [30, -30, 64, 0, 0],
                                [40, -30, 64, 0, 0],
                                [50, -30, 64, 0, 0],
                            ]
                            pyxel.play(0, 1)
                        else:
                            self.enemies = [
                                [-50, -30, 64, 0, 0],
                                [-40, -30, 64, 0, 0],
                                [-30, -30, 64, 0, 0],
                                [-20, -30, 64, 0, 0],
                            ] 
                            pyxel.play(0, 2)
            if len(self.enemies) > 0:
                enemy_sx = sum(
                    int(e[0] / e[2] * 128) + 128
                    for e in self.enemies if e[2] > 0
                ) / len(self.enemies)
                
                near = any(enemy[2] < 20 for enemy in self.enemies)
                if near:
                    if enemy_sx > 128:
                        self.rx -= 4
                    else:
                        self.rx += 4
                else:
                    self.rx += (120 - self.rx) * 0.05
                         
                if self.turn == 5:
                    self.enemies = []
                    self.rx = 128 - 8
                    self.ry = 200 - 8 
                    self.turn5_frame = pyxel.frame_count
            if self.turn >= 5:
                if pyxel.frame_count - self.turn5_frame > 64 and not self.missile_fired:
                      self.missiles.append([
                          self.enemy2_x,
                          self.enemy2_y,
                          self.enemy2_z
                      ])
                      self.missile_fired = True
                      pyxel.play(0, 3)
                         
                for missile in self.missiles:
                   target_x = (self.rx + 8 - 128) / 128 * missile[2]
                   target_y = (self.ry + 8 - 128) / 128 * missile[2]
                   missile[0] += (target_x - missile[0]) * 0.05
                   missile[1] += (target_y - missile[1]) * 0.05
                   missile[2] -= 5
                   
                prev_count = len(self.missiles)
                self.missiles = [
                    m for m in self.missiles
                    if not (abs(int(m[0] / max(m[2], 1) * 128) + 128 - (self.rx + 8)) < 8 and abs(int(m[1] / max(m[2], 1) * 128) + 128 - (self.ry + 8)) < 8)
                ]
                
                if len(self.missiles) < prev_count:
                    self.flash_timer = 15
                    self.enemy_missile_hit = True
                if self.flash_timer > 0:
                    self.flash_timer -= 1  
                
                if self.enemy_missile_hit and self.flash_timer == 0 and not self.player_missile_fired:  
                    self.player_missiles.append([
                        self.rx + 8,
                        self.ry + 8,
                    ]) 
                    self.player_missile_fired = True
                    pyxel.play(0, 4)
                
                prev_count2 = len(self.player_missiles)     
                for missile in self.player_missiles:
                    z = self.enemy2_z
                    target_x = int(self.enemy2_x / z * 128) + 128
                    target_y = int(self.enemy2_y / z * 128) + 128
                    dx = target_x - missile[0]
                    dy = target_y - missile[1]
                    missile[0] += dx * 0.1
                    missile[1] += dy * 0.1 
                z = self.enemy2_z
                target_x = int(self.enemy2_x / z * 128) + 128
                target_y = int(self.enemy2_y / z * 128) + 128
                self.player_missiles = [
                    m for m in self.player_missiles
                    if not (abs(m[0] - target_x) < 8 and abs(m[1] - target_y) < 8)
                ]
                    
                if len(self.player_missiles) < prev_count2:
                    self.flash_timer2 = 15  
                    self.player_missile_hit = True
                if self.flash_timer2 > 0:
                    self.flash_timer2 -= 1  
                if self.player_missile_hit and self.flash_timer2 == 0 and self.rush_timer == 0 and not self.enemy2_rush:
                    self.rush_timer = 60
                
                if self.rush_timer > 0:
                    self.rush_timer -= 1
                    
                    if self.rush_timer == 0:
                        self.enemy2_rush = True
                        pyxel.play(0, 5)
                        
                if self.enemy2_rush and not self.enemy2_gone:
                    self.enemy2_z -= self.enemy2_z * 0.05 + 1
                    self.enemy2_y += 1
                    if self.enemy2_z <= 1:
                        self.enemy2_z = 1
                    
                    r = max(3, int(128 / self.enemy2_z * 10))
                    if r >= 200 and self.enemy2_rush:
                        self.enemy2_gone = True
                        self.gone_frame = pyxel.frame_count
                
                if self.enemy2_z <= 1 and self.enemy2_rush:
                    self.enemy2_gone = True
                    self.gone_frame = pyxel.frame_count
                    
            if self.enemy2_gone:
                elapsed_gone = pyxel.frame_count - self.gone_frame
                if elapsed_gone > 60:
                    if not self.warning_sound_playing and not self.warning_sound_done:
                        pyxel.playm(1, loop=True)
                        self.warning_sound_playing = True
                    if not self.warping:
                        self.warp_speed += 0.5
                        if self.warp_speed >= 60:
                            self.warping = True
                    else:
                        if self.warp_speed > 4:
                            self.warp_speed -= 0.5
                            if self.warp_speed <= 4:
                                self.warp_speed = 4
                                pyxel.stop(0)
                                self.warning_sound_playing = False
                                self.warning_sound_done = True
                if self.enemy2_gone and self.warping and self.warp_speed <= 4:
                    if self.boss_appear_timer == 0 and not self.boss_visible:
                        self.boss_appear_timer = 60
                        pyxel.play(0, 8)
                    if self.boss_appear_timer > 0:
                        self.boss_appear_timer -= 1
                        if self.boss_appear_timer == 0:
                            self.boss_visible = True 
                            self.boss_visible_frame = pyxel.frame_count
                            pyxel.playm(2, loop=True)
                            self.boss_bgm_playing = True
                            
                    if self.boss_visible:
                        elapsed_boss = pyxel.frame_count - self.boss_visible_frame
                        if elapsed_boss == 60:
                            self.boss_missiles.append([80, 48, 0, 4])
                            pyxel.play(0, 9)   
                        elif elapsed_boss == 90:
                            self.boss_missiles.append([176, 48, 0, 4]) 
                        elif elapsed_boss == 120:
                            self.boss_missiles.append([80, 48, 0, 4])    
                        elif elapsed_boss == 160:
                            self.boss_missiles.append([176, 48, 0, 4]) 
                        
                        for missile in self.boss_missiles:
                            missile[0] += missile[2] 
                            missile[1] += missile[3]
                            if missile[1] > 80:
                                if missile[0] < 128:
                                    self.rx += 8
                                else:
                                    self.rx -= 8
                        
                        all_boss_out = all(m[1] > 256 for m in self.boss_missiles)
                        
                        if all_boss_out and len(self.boss_missiles) > 0:
                            if self.player_shot_count < 3:
                                self.player_shot_timer += 1
                                if self.player_shot_timer % 15 == 0:
                                    bx = 128
                                    by = 64
                                    dx = (bx - (self.rx + 8)) * 0.1
                                    dy = (by - (self.ry + 8)) * 0.1
                                    self.player_missiles2.append([self.rx + 8, self.ry + 8, dx, dy])
                                    self.player_shot_count += 1
                                    pyxel.play(0, 10)
                        
                        for missile in self.player_missiles2:
                            missile[0] += missile[2]
                            missile[1] += missile[3]
                            
                        bx = 128
                        by = 64
                        
                        prev_count3 = len(self.player_missiles2)
                        self.player_missiles2 = [
                            m for m in self.player_missiles2
                            if not(abs(m[0] - bx) < 10 and abs(m[1] - by) < 10)
                        ]
                        
                        if len(self.player_missiles2) < prev_count3:
                            self.boss_hp -= 1
                            if self.boss_hp == 2:
                                self.boss_flash_timer = 10
                            elif self.boss_hp == 1:
                                self.boss_flash_timer = 10
                            elif self.boss_hp == 0:
                                self.boss_flash_timer = 40
                        
                        if self.boss_flash_timer > 0:
                            self.boss_flash_timer -= 1
                            
                        self.rx +=(120 - self.rx) * 0.20
                        self.rx = max(0, min(240, self.rx))
                        
                        if self.boss_hp == 0 and self.boss_flash_timer == 0 and self.boomerang_timer == 0 and not self.boomerang_active and self.boomerang_count == 0:
                            self.boomerang_timer = 60
                        
                        if self.boomerang_count == 1 and self.player_damage_timer == 0 and not self.boomerang_active and self.boomerang_timer == 0:
                            self.boomerang_timer = 64
                            self.boomerang_x = 176
                            self.boomerang_y = 64
                        
                        if self.boomerang_timer > 0:
                            self.boomerang_timer -= 1
                            if self.boomerang_timer == 0:
                                self.boomerang_active = True
                                pyxel.play(0, 11)
                        
                        if self.boomerang_active:
                            self.boomerang_x += (self.rx + 8 - self.boomerang_x) * 0.1
                            self.boomerang_y += (self.ry + 8 - self.boomerang_y) * 0.1
                            
                            if abs(self.boomerang_x - (self.rx + 8)) < 10 and abs(self.boomerang_y - (self.ry + 8)) < 10:
                                self.boomerang_active = False
                                self.boomerang_count += 1
                               
                                if self.boomerang_count == 1:
                                    self.player_damage_timer = 20
                                elif self.boomerang_count == 2:
                                    self.player_damage_timer = 40
                        
                        if self.player_damage_timer > 0:
                            self.player_damage_timer -= 1 
                        
                        if self.boomerang_count == 2 and self.player_damage_timer == 0 and not self.big_missile_fired:
                            self.big_missile_jitter = True
                            self.big_missile_jitter_timer = 60
                            self.big_missile_fired = True 
                            pyxel.play(0, 12)
                        
                        if self.big_missile_jitter_timer > 0:
                            self.big_missile_jitter_timer -= 1
                            if self.big_missile_jitter_timer == 0:
                                self.big_missile_jitter = False
                                self.big_missile_active = True
                                pyxel.play(0, 13)
                        
                        if self.big_missile_active:
                            self.big_missile_x += (self.rx + 8 - self.big_missile_x) * 0.2
                            self.big_missile_y += (self.ry + 8 - self.big_missile_y) * 0.2
                            if abs(self.big_missile_x - (self.rx + 8)) < 10 and abs(self.big_missile_y - (self.ry + 8)) < 10:
                                self.big_missile_active = False
                                self.big_missile_hit_timer = 64
                            
                        if self.big_missile_hit_timer > 0:
                            self.big_missile_hit_timer -= 1
                        
                        if self.big_missile_hit_timer == 0 and not self.big_missile_active and self.big_missile_fired and not self.attack2_fired:
                            self.attack2_timer += 1
                            if self.attack2_timer > 60:
                                if self.attack2_shot_count < 3:
                                    self.attack2_shot_timer += 1
                                    if self.attack2_shot_timer % 3 == 0:
                                        pyxel.play(0, 14)
                                    bx = 128
                                    by = 64
                                    dx = (bx - (self.rx + 8)) * 0.1
                                    dy = (by - (self.ry + 8)) * 0.1
                                    self.attack2_missiles.append([self.rx + 8, self.ry + 8, dx, dy])
                                    self.attack2_shot_count += 1
                                elif self.attack2_shot_count == 3:
                                    self.attack2_fired = True
                        
                        for missile in self.attack2_missiles:
                            missile[0] += missile[2]
                            missile[1] += missile[3]
                            
                        prev_attack2 = len(self.attack2_missiles)
                        
                        self.attack2_missiles = [
                            m for m in self.attack2_missiles
                            if not(abs(m[0] - bx) < 10 and abs(m[1] - by) < 10)
                        ]
                        
                        if len(self.attack2_missiles) == 0 and  prev_attack2 > 0:
                                self.attack2_flash_timer = 20
                        if self.attack2_flash_timer > 0:
                            self.attack2_flash_timer -= 1
                        
                        for missile in self.special_missiles:
                            missile[0] += missile[2]
                            missile[1] += missile[3]    
                            
                        if self.attack2_flash_timer == 0 and len(self.attack2_missiles) == 0 and self.attack2_fired and not self.special_missile_fired :
                            self.special_timer += 1
                            if self.special_timer > 60:
                                self.special_shot_timer += 1
                                if self.special_shot_timer % 3 == 0:
                                    if self.special_shot_count == 0:
                                        pyxel.play(0, 15)
                                    if self.special_shot_count < 9:
                                        self.special_missiles.append([
                                            self.rx + 8,
                                            self.ry + 8,
                                            0,
                                            -6
                                        ])
                                        self.special_shot_count += 1
                        
                        if self.special_shot_count >= 9 and not self.special_missile_fired:
                            self.special_missile_fired = True
                        
                        if self.special_missile_fired and not self.special_flash_done:
                            bx, by = 128, 64
                            prev_special = len(self.special_missiles)
                            self.special_missiles = [
                                m for m in self.special_missiles
                                if not (abs(m[0] - bx) < 10 and abs(m[1] - by) < 10)
                            ]
                            if len(self.special_missiles) == 0 and prev_special > 0:
                                self.special_flash_timer = 30
                                self.special_flash_done = True
                        if self.special_flash_timer > 0:
                            self.special_flash_timer -= 1
                            
                        if self.special_flash_done and self.special_flash_timer == 0 and not self.final_missile_jitter and not self.final_missile_active and not self.final_missile_hit:
                            self.final_missile_jitter = True
                            self.final_missile_jitter_timer = 60
                            pyxel.play(0, 16)
                            
                        if self.final_missile_jitter_timer > 0:
                            self.final_missile_jitter_timer -= 1
                            self.boss_dodge_x += random.uniform(-2, 2)
                            self.boss_dodge_x = max(-40, min(40, self.boss_dodge_x))
                            if self.final_missile_jitter_timer == 0:
                                self.final_missile_jitter = False
                                self.boss_dodge_x = 0
                                self.final_missile_active = True
                                self.final_missile_timer = 60
                                pyxel.play(0, 17)
                                
                        if self.final_missile_timer > 0:
                            self.final_missile_timer -= 1
                            if self.final_missile_timer == 0:
                                self.final_missile_active = False
                                self.final_missile_hit = True
                                self.boss_exploding = True
                                self.explosion_timer = 40
                                pyxel.play(0, 18)
                                if self.boss_bgm_playing:
                                    pyxel.stop(2)
                                    pyxel.stop(3)
                                    self.boss_bgm_playing = False
                        if self.boss_exploding:
                            self.explosion_timer -= 1
                            if self.explosion_timer == 0:
                                self.boss_exploding = False
                                self.boss_visible = False
                                self.scene = "ending"
                                self.ending_start_frame = pyxel.frame_count
                                
        elif self.scene == "ending":
            if self.ending_start_frame == 0:
                self.ending_start_frame = pyxel.frame_count
                self.rx = 128 - 8
                self.ry = 200 - 8
                self.warping = False
                self.warp_speed = 4
            
            elapsed = pyxel.frame_count - self.ending_start_frame
            if elapsed < 64:
                self.warp_speed += 0.5
            elif elapsed < 210:
                if elapsed == 64:
                    pyxel.play(0, 19)
                progress = (elapsed - 64) / 90
                target_x = 128 - 8
                target_y = 64 - 8
                self.rx += (target_x - self.rx) * 0.05
                self.ry += (target_y - self.ry) * 0.05
                self.player_scale = 1.0 - progress
            elif elapsed < 330:
                pass
            elif elapsed >= 330:
                self.reset_game()
                self.scene = "title"
                self.title_start_frame = pyxel.frame_count
                self.ending_start_frame = 0 

    def draw(self):
        pyxel.cls(BG)
        for star in self.stars:
            z = star[2]
            sx = int(star[0] / z * 128) + 128
            sy = int(star[1] / z * 128) + 128
            if 0 <= sx < 256 and 0 <= sy < 256:
                if z < 128:
                    pyxel.pset(sx, sy, BRIGHT)
                else:
                    pyxel.pset(sx, sy, DIM)
                  
        if self.scene == "title":
            title = "STAR TRIP"
            tx = (256 - len(title) * 4) // 2
            ty = 256 // 2 - 10
            pyxel.text(tx + 1, ty + 1, title, DIM)
            pyxel.text(tx, ty, title, BRIGHT)
            pyxel.trib(tx + 20, ty - 20, tx - 90, ty + 40, tx + 120, ty + 40, DIM)
            
            if pyxel.frame_count % 10 < 8:
                sub = "INTO THE STARS"
                sx2 = (256 - len(sub) * 4) // 2
                sy2 = 256 // 2 + 12
                pyxel.text(sx2, sy2, sub, BRIGHT)
                
        elif self.scene == "game":
            pyxel.text(15, 10, "DEMO MODE", DIM)
            pyxel.text(15, 12, "DEMO MODE", BRIGHT)
            self.draw_player(self.rx + 8, self.ry + 8)
            
            if self.elapsed < 90:
                start_title = "TRIP ON"
                tx = (256 - len(start_title) * 4) // 2
                ty = 256 // 2 - 30
                pyxel.text(tx + 1, ty + 1, start_title, DIM)
                pyxel.text(tx, ty, start_title, BRIGHT)
            elif self.elapsed > 120:
                for enemy in self.enemies:
                    z = enemy[2]
                    if z <= 0:
                        continue
                    sx = int(enemy[0] / z * 128) + 128
                    sy = int(enemy[1] / z * 128) + 128
                    size = max(2, int(64 / z * 8))
                    if 0 <= sx < 256 and 0 <= sy < 256:
                        self.draw_enemy(sx, sy, size)
                    
                if self.turn >= 5 and not self.enemy2_gone:
                    z = self.enemy2_z
                    if self.enemy2_rush:
                        shake = 0
                    else:
                        shake = int(math.sin(pyxel.frame_count * 1.5) * 1.5)   
                    bx = int(self.enemy2_x / z * 128) + 128 + shake
                    by = int(self.enemy2_y / z * 128) + 128
                    r = max(3, int(128 / z * 10))
                    pyxel.circb(bx, by, r, BRIGHT)
                    
                    for missile in self.missiles:
                        z = missile[2]
                        if z <= 0:
                            continue
                        mx = int(missile[0] / z * 128) + 128
                        my = int(missile[1] / z * 128) + 128
                        size = max(1, int(64 / z * 4))
                        if 0 <= mx < 256 and 0 <= my < 256:
                            pyxel.trib(mx, my - size, mx - size, my + size, mx + size, my + size, BRIGHT)
                            
                    for missile in self.player_missiles:
                        mx = int(missile[0])
                        my = int(missile[1]) 
                        size = 3
                        if 0 <= mx < 256 and 0 <= my < 256:
                            pyxel.trib(mx, my - size, mx - size, my+ size, mx + size, my + size, BRIGHT)
                            
                    if self.flash_timer > 0:
                        if self.flash_timer % 4 < 2:
                            pyxel.cls(BRIGHT)
                        else:
                            pyxel.cls(BG)
                            
                    if self.flash_timer2 > 0:
                        if self.flash_timer2 % 4 < 2:
                            pyxel.cls(BRIGHT)
                        else:
                            pyxel.cls(BG)
                            
                if self.enemy2_gone:
                    elapsed_gone = pyxel.frame_count - self.gone_frame
                    if elapsed_gone > 60:
                        warning = "WARNING"
                        tx = (256 - len(warning) * 4) // 2
                        ty = 256 // 2
                        if pyxel.frame_count % 40 < 20 and self.warp_speed > 4:
                            pyxel.text(tx + 1, ty + 1, warning, DIM)
                            pyxel.text(tx, ty, warning, BRIGHT)
                     
                    if self.warp_speed <= 4:
                        # ボスの姿は、爆発中は描かない(爆発の輪だけを残す)
                        if self.boss_visible and not self.boss_exploding:
                            jitter_x = int(self.boss_dodge_x) if self.final_missile_jitter else 0
                            self.draw_boss_vector(128 + jitter_x, 58)
                            
                            elapsed_boss = pyxel.frame_count - self.boss_visible_frame
                            if elapsed_boss < 120:
                                name = "Boss : Don Carlos"
                                pyxel.text(131, 78, name, DIM)
                                pyxel.text(130, 77, name, BRIGHT)
                                
                            for missile in self.boss_missiles:
                                mx = int(missile[0])
                                my = int(missile[1])
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    size = max(2, missile[1] / 20)
                                    pyxel.circb(mx, my, size, BRIGHT)
                            
                            for missile in self.player_missiles2:
                                mx = int(missile[0])
                                my = int(missile[1])
                                size = 3
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    pyxel.trib(mx, my - size, mx - size, my + size, mx + size, my + size, BRIGHT)
                            if self.boomerang_active:
                                size = max(4, int(self.boomerang_y / 10))
                                self.draw_boomerang(int(self.boomerang_x), int(self.boomerang_y), size)
                            if self.boss_flash_timer > 0:
                                if self.boss_hp == 0:
                                    if self.boss_flash_timer % 4 < 2:
                                        pyxel.cls(BRIGHT)
                                    else:
                                        pyxel.cls(BG)
                                else:
                                    pyxel.cls(BRIGHT)
                            
                            if self.player_damage_timer > 0:
                                if self.player_damage_timer % 4 < 2:
                                    pyxel.cls(BRIGHT)
                                else:
                                    pyxel.cls(BG)
                            
                            if self.big_missile_jitter:
                                shake = int(math.sin(pyxel.frame_count * 3)*3)
                                size = 10
                                self.draw_big_missile(int(self.big_missile_x) + shake, int(self.big_missile_y), size)
                                
                            if self.big_missile_active:
                                size = max(8, int(self.big_missile_y / 10))
                                self.draw_big_missile(int(self.big_missile_x), int(self.big_missile_y), size)
                            
                            if self.big_missile_hit_timer > 0:
                                if self.big_missile_hit_timer % 8 < 4:
                                    pyxel.cls(BRIGHT)
                                else:
                                    pyxel.cls(BG)
                            
                            for missile in self.attack2_missiles:
                                mx = int(missile[0])
                                my = int(missile[1])
                                size = 3
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    pyxel.trib(mx, my - size, mx - size, my + size, mx + size, my + size, BRIGHT)
                            
                            if self.attack2_flash_timer > 0:
                                if self.attack2_flash_timer % 4 < 2:
                                    pyxel.cls(BRIGHT)
                                else:
                                    pyxel.cls(BG)
                                
                            for missile in self.special_missiles:
                                mx = int(missile[0])
                                my = int(missile[1])
                                size = 3
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    pyxel.trib(mx, my - size, mx - size, my + size, mx + size, my + size, BRIGHT)
                        elif self.boss_appear_timer > 0:
                            if self.boss_appear_timer % 4 < 2:
                                self.draw_boss_vector(128, 58)
                        
                        if self.special_flash_timer > 0:
                           if self.special_flash_timer % 4 < 2:
                               pyxel.cls(BRIGHT)
                           else:
                               pyxel.cls(BG)
                        
                        if self.final_missile_jitter:
                            size = self.get_change_size(self.final_missile_jitter_timer)
                            self.draw_final_charge(self.rx + 8, self.ry - 8, size)
                        
                        if self.final_missile_active:
                            x1, y1 = self.rx + 8, self.ry + 8
                            x2, y2 = 128, 64
                            pyxel.line(x1, y1, x2, y2, BRIGHT)
                            pyxel.line(x1 - 1, y1, x2 - 1, y2, BRIGHT)
                            pyxel.line(x1 - 2, y1, x2 - 2, y2, DIM)
                            pyxel.line(x1 + 1, y1, x2 + 1, y2, BRIGHT)
                            pyxel.line(x1 + 2, y1, x2 + 2, y2, DIM)
                        
                        if self.boss_exploding:
                            self.draw_explosion(128 - 2, 58, self.explosion_timer)
                            
        elif self.scene == "ending":
            elapsed = pyxel.frame_count - self.ending_start_frame
            if elapsed < 120:
                self.draw_player(self.rx + 8, self.ry + 8)
            else:
                self.draw_player_ending(self.rx + 8, self.ry + 8, self.player_scale)
            if elapsed >= 200:
                # 正月モード:2行表示(上段:あけおめ、下段:いつもの締めの言葉)
                line1 = "A HAPPY NEW YEAR 2027"
                line2 = "UNTIL THE NEXT STAR TRIP"
                tx1 = (256 - len(line1) * 4) // 2
                tx2 = (256 - len(line2) * 4) // 2
                ty1 = 256 // 2 - 6
                ty2 = 256 // 2 + 6
                pyxel.text(tx1 + 1, ty1 + 1, line1, DIM)
                pyxel.text(tx1, ty1, line1, BRIGHT)
                pyxel.text(tx2 + 1, ty2 + 1, line2, DIM)
                pyxel.text(tx2, ty2, line2, BRIGHT)

    def draw_enemy(self, cx, cy, size):
        pyxel.trib(cx, cy-size, cx-size, cy, cx+size, cy, BRIGHT)
        pyxel.trib(cx-size, cy, cx+size, cy, cx, cy+size, BRIGHT)
    
    def draw_player(self, cx, cy):
        pyxel.trib(cx, cy - 8, cx - 4, cy, cx + 4, cy, BRIGHT)
        pyxel.trib(cx - 4, cy, cx + 4, cy, cx, cy + 4, BRIGHT)
        
        pyxel.trib(cx - 4, cy - 2, cx - 22, cy + 4, cx - 4, cy + 4, BRIGHT)
        pyxel.trib(cx + 4, cy - 2, cx + 4, cy + 4, cx + 22, cy + 4, BRIGHT)
        
        pyxel.line(cx - 22, cy + 4, cx - 16, cy - 2, BRIGHT)
        pyxel.line(cx + 22, cy + 4, cx + 16, cy - 2, BRIGHT)
        
        pyxel.trib(cx - 3, cy + 4, cx + 3, cy + 4, cx, cy + 14, DIM)
        pyxel.trib(cx - 2, cy + 4, cx + 2, cy + 4, cx, cy + 10, BRIGHT)
    
    def draw_boss_vector(self, cx, cy):
        # 今のドット絵のシルエット(帽子+顔)を線画で再現
        # 帽子のつば
        pyxel.line(cx - 10, cy - 2, cx + 10, cy - 2, BRIGHT)
        # 帽子の山
        pyxel.trib(cx - 5, cy - 2, cx + 5, cy - 2, cx, cy - 9, BRIGHT)
        # 顔の輪郭
        pyxel.circb(cx, cy + 4, 7, BRIGHT)
        # 目
        pyxel.line(cx - 4, cy + 2, cx - 2, cy + 2, BRIGHT)
        pyxel.line(cx + 2, cy + 2, cx + 4, cy + 2, BRIGHT)
        # 口ひげ
        pyxel.line(cx - 3, cy + 7, cx - 1, cy + 6, DIM)
        pyxel.line(cx + 1, cy + 6, cx + 3, cy + 7, DIM)
    
    def draw_boomerang(self, cx, cy, size):
        if pyxel.frame_count % 4 < 2:
            pyxel.rectb(cx - size, cy - size // 4, size * 2, size // 2, BRIGHT)
        else:
            pyxel.rectb(cx - size // 4, cy - size, size // 2, size * 2, BRIGHT)
    
    def draw_big_missile(self, cx, cy, size):
        pyxel.circb(cx, cy, size, BRIGHT)
        pyxel.line(cx - 20, cy, cx + 20, cy, BRIGHT)
        pyxel.line(cx, cy - 20, cx, cy + 20, BRIGHT)
    
    def draw_final_charge(self, cx, cy, size):
        pyxel.circb(cx, cy, size, BRIGHT)
        for angle in (0, 90, 180, 270):
            rad = math.radians(angle)
            dx = int(math.cos(rad) * (size + 6))
            dy = int(math.sin(rad) * (size + 6))
            pyxel.line(cx, cy, cx + dx, cy + dy, BRIGHT)
    
    def get_change_size(self, timer):
        elapsed = 64 - timer
        phase = elapsed // 20
        progress = elapsed % 20
        if phase >= 2:
            size = min(progress, 10)
        else:
            if progress < 10:
                size = progress
            else:
                size = 20 - progress
        return size
        
    def draw_explosion(self, cx, cy, timer):
        size = max(1, 64 - timer)
        pyxel.circb(cx, cy, size // 2, BRIGHT)
        pyxel.circb(cx, cy, size - 3, BRIGHT)
        pyxel.circb(cx, cy, size, BRIGHT)
        pyxel.circb(cx, cy, size + 3, DIM)
        for i in range(16):
            angle = i * math.pi / 8
            dx = int(math.cos(angle) * size * 1.5)
            dy = int(math.sin(angle) * size * 1.5)
            pyxel.pset(cx + dx, cy + dy, BRIGHT)
    
    def draw_player_ending(self, cx, cy, scale):
        size = int(8 * scale)
        if size <= 0:
            return
        pyxel.trib(cx, cy - size, cx - size, cy + size, cx + size, cy + size, BRIGHT)
    
    def reset_game(self):
        self.rx = 128 - 8
        self.ry = 200 - 8
        self.init_stars()
        self.warp_speed = 4
        self.warping = False
        self.game_start_frame = 0
        
        self.turn = 1
        self.enemies = [
            [20, -30, 64, 0, 0],
            [30, -30, 64, 0, 0],
            [40, -30, 64, 0, 0],
            [50, -30, 64, 0, 0],
        ]
        self.elapsed = 0
        self.enemy2_x = 0
        self.enemy2_y = -30
        self.enemy2_z = 100
        self.rush_timer = 0
        self.enemy2_rush = False
        self.enemy2_gone = False
        self.gone_frame = 0
        
        self.missiles = []
        self.missile_fired = False
        self.flash_timer = 0
        self.flash_timer2 = 0
        
        self.player_missile_fired = False
        self.enemy_missile_hit = False
        self.player_missiles = []
        self.player_missile_hit = False
        
        self.boss_appear_timer = 0
        self.boss_visible = False
        self.boss_visible_frame = 0
        self.boss_shot_count = 0
        self.boss_missiles = []
        self.boss_hp = 3
        self.boss_flash_timer = 0
        
        self.player_shot_count = 0
        self.player_shot_timer = 0
        self.player_missiles2 = []
        self.player_damage_timer = 0
        
        self.boomerang_x = 80
        self.boomerang_y = 64
        self.boomerang_active = False
        self.boomerang_count = 0
        self.boomerang_timer = 0
        
        self.big_missile_x = 80
        self.big_missile_y = 64
        self.big_missile_active = False
        self.big_missile_fired = False
        self.big_missile_jitter = False
        self.big_missile_jitter_timer = 0
        
        self.big_missile_hit_timer = 0
        
        self.attack2_timer = 0
        self.attack2_shot_count = 0
        self.attack2_shot_timer = 0
        self.attack2_missiles = []
        self.attack2_flash_timer = 0
        self.attack2_fired = False
        
        self.special_missiles = []
        self.special_timer = 0
        self.special_shot_count = 0
        self.special_shot_timer = 0
        self.special_missile_fired = False
        self.special_flash_timer = 0
        self.special_flash_done = False
        
        self.final_missile_jitter = False
        self.final_missile_jitter_timer = 0
        self.final_missile_active = False
        self.final_missile_timer = 0
        self.final_missile_hit = False
        
        self.boss_dodge_x = 0
        
        self.boss_exploding = False
        self.explosion_timer = 0
        
        self.ending_start_frame = 0
        self.player_scale = 1.0
        
        self.warning_sound_done = False
        self.boss_bgm_playing = False

App()