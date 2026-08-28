import pyxel
import random
import math

# 星の数
NUM_STARS = 128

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
                   # 自機の画面座標を3D座標に変換
                   target_x = (self.rx + 8 - 128) / 128 * enemy[2]
                   target_y = (self.ry + 8 - 128) / 128 * enemy[2] * 2
                   
                   # x, yを自機方向へ少しずつ動かす
                   enemy[0] += (target_x - enemy[0]) * 0.05
                   enemy[1] += (target_y - enemy[1]) * 0.05
                   
                   # zを減らす
                   enemy[2] -= 3
                 
                
                # 敵が全部画面外かチェック
                all_out = all(
                    enemy[2] <= 0
                    for enemy in self.enemies
                )
                
                # 敵が全部画面外になったら画面切り替え
                if all_out:
                    self.turn += 1
                    if self.turn  <= 4:
                        if self.turn % 2 == 1:   # 奇数ターンは右上から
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
                            
            # 敵の平均x座標を計算
            # 敵がいる場合のみ　len()が0のときのゼロ割エラー対策
            if len(self.enemies) > 0:
                enemy_sx = sum(
                    int(e[0] / e[2] * 128) + 128
                    for e in self.enemies if e[2] > 0
                ) / len(self.enemies)
                
                # 自機の回避
                near = any(enemy[2] < 20 for enemy in self.enemies)
                if near:
                    if enemy_sx > 128:
                        self.rx -= 4
                    else:
                        self.rx += 4
                else:
                    self.rx += (120 - self.rx) * 0.05 # 中央へ戻る  
                         
                if self.turn == 5:
                    self.enemies = []
                    self.rx = 128 - 8
                    self.ry = 200 - 8 
                    self.turn5_frame = pyxel.frame_count
            if self.turn >= 5:
                # 発射
                if pyxel.frame_count - self.turn5_frame > 64 and not self.missile_fired:
                      self.missiles.append([
                          self.enemy2_x,
                          self.enemy2_y,
                          self.enemy2_z
                      ])
                      self.missile_fired = True
                      pyxel.play(0, 3)
                         
                # ミサイルを自機へ向けて移動
                for missile in self.missiles:
                   target_x = (self.rx + 8 - 128) / 128 * missile[2]
                   target_y = (self.ry + 8 - 128) / 128 * missile[2]
                   missile[0] += (target_x - missile[0]) * 0.05
                   missile[1] += (target_y - missile[1]) * 0.05
                   missile[2] -= 5 # zを減らす 迫ってくる
                   
                # 当たり判定とタイマーの起動   
                # 当たったミサイルをリストから消去しつつ当たったかどうかノフラグを受け取る
                prev_count = len(self.missiles)
                self.missiles = [
                    m for m in self.missiles
                    if not (abs(int(m[0] / max(m[2], 1) * 128) + 128 - (self.rx + 8)) < 8 and abs(int(m[1] / max(m[2], 1) * 128) + 128 - (self.ry + 8)) < 8)
                ]
                
                # リストの数が減っていたら「当たった」ということなので、タイマーをセット
                if len(self.missiles) < prev_count:
                    self.flash_timer = 15
                    self.enemy_missile_hit = True
                # タイマーが動いていたらカウントダウン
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
                # 自機ミサイルを敵へ向けて移動
                for missile in self.player_missiles:
                    z = self.enemy2_z
                    target_x = int(self.enemy2_x / z * 128) + 128
                    target_y = int(self.enemy2_y / z * 128) + 128
                    dx = target_x - missile[0]
                    dy = target_y - missile[1]
                    missile[0] += dx * 0.1
                    missile[1] += dy * 0.1 
                # 当たり判定 敵の●に近づいたら消す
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
                # 青白点滅が終わったらrush_timerをセット
                if self.player_missile_hit and self.flash_timer2 == 0 and self.rush_timer == 0 and not self.enemy2_rush:
                    self.rush_timer = 60 # 約2秒ジジジ
                
                # rush_timerカウントダウン
                if self.rush_timer > 0:
                    self.rush_timer -= 1
                    
                    if self.rush_timer == 0:
                        self.enemy2_rush = True # 突進開始 
                        pyxel.play(0, 5)
                        
                # 突進中はzを減らす
                if self.enemy2_rush and not self.enemy2_gone:
                    self.enemy2_z -= self.enemy2_z * 0.05 + 1
                    self.enemy2_y += 1
                    if self.enemy2_z <= 1:
                        self.enemy2_z = 1
                    
                    # rを計算して画面全体を覆ったら消す
                    r = max(3, int(128 / self.enemy2_z * 10))
                    if r >= 200 and self.enemy2_rush:
                        self.enemy2_gone = True
                        self.gone_frame = pyxel.frame_count
                
                # zが1になったら●を消す
                if self.enemy2_z <= 1 and self.enemy2_rush:
                    self.enemy2_gone = True
                    self.gone_frame = pyxel.frame_count
                    
            # 加速 減速
            if self.enemy2_gone:
                # print(f"warp_speed: {self.warp_speed}, elapsed_gone: {pyxel.frame_count - self.gone_frame}")
                elapsed_gone = pyxel.frame_count - self.gone_frame
                if elapsed_gone > 60:
                    if not self.warning_sound_playing and not self.warning_sound_done:
                        
                        pyxel.playm(1, loop=True)
                        self.warning_sound_playing = True
                    if not self.warping:
                        self.warp_speed += 0.5
                        if self.warp_speed >= 60:
                            self.warping = True # 最大に達したら減速フェーズ
                    else:
                        if self.warp_speed > 4:
                            self.warp_speed -= 0.5
                            if self.warp_speed <= 4:
                                self.warp_speed = 4
                                pyxel.stop(0)
                                self.warning_sound_playing = False
                                self.warning_sound_done = True
                # ボス出現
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
                            
                    # ボスミサイル発射処理
                    if self.boss_visible:
                        elapsed_boss = pyxel.frame_count - self.boss_visible_frame
                        if elapsed_boss == 60:
                            self.boss_missiles.append([80, 48, 0, 4])
                            pyxel.play(0, 9)   
                        elif elapsed_boss == 90:
                            dx = (self.rx + 8 - 220) * 0.03
                            dy = (self.ry + 8 - 64) * 0.03
                            self.boss_missiles.append([176, 48, 0, 4]) 
                        elif elapsed_boss == 120:
                            dx = (self.rx + 8 - 30) * 0.03
                            dy = (self.ry + 8 - 64) * 0.03
                            self.boss_missiles.append([80, 48, 0, 4])    
                        elif elapsed_boss == 160:
                            dx = (self.rx + 8 - 220) * 0.03
                            dy = (self.ry + 8 - 64) * 0.03
                            self.boss_missiles.append([176, 48, 0, 4]) 
                        
                        for missile in self.boss_missiles:
                            missile[0] += missile[2] 
                            missile[1] += missile[3]
                                                        
                            # 回避処理
                            if missile[1] > 80:
                                if missile[0] < 128:
                                    self.rx += 8
                                else:
                                    self.rx -= 8
                        
                        # ボスのミサイルが画面外に出たら発射開始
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
                        
                        # ミサイル移動
                        for missile in self.player_missiles2:
                            missile[0] += missile[2]
                            missile[1] += missile[3]
                            
                        # 自機ミサイル2の当たり判定
                        bx = 128
                        by = 64
                        
                        prev_count3 = len(self.player_missiles2)
                        self.player_missiles2 = [
                            m for m in self.player_missiles2
                            if not(abs(m[0] - bx) < 10 and abs(m[1] - by) < 10)
                        ]
                        
                        # 当たったらボスHPを減らす
                        if len(self.player_missiles2) < prev_count3:
                            self.boss_hp -= 1
                            if self.boss_hp == 2:
                                self.boss_flash_timer = 10
                            elif self.boss_hp == 1:
                                self.boss_flash_timer = 10
                            elif self.boss_hp == 0:
                                self.boss_flash_timer = 40  # 3発目長め
                        
                        # bossフラッシュタイマーカウントダウン
                        if self.boss_flash_timer > 0:
                            self.boss_flash_timer -= 1
                            
                    
                        
                        self.rx +=(120 - self.rx) * 0.20 # 中央へ戻る
                        # 画面端制限
                        self.rx = max(0, min(240, self.rx))
                        
                        # 点滅終了後 ブーメラン発動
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
                        
                        # ブーメランを自機へ向けて移動
                        if self.boomerang_active:
                            self.boomerang_x += (self.rx + 8 - self.boomerang_x) * 0.1
                            self.boomerang_y += (self.ry + 8 - self.boomerang_y) * 0.1
                            
                            # 当たり判定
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
                        
                        # ジジジタイマーカウントダウン
                        if self.big_missile_jitter_timer > 0:
                            self.big_missile_jitter_timer -= 1
                            if self.big_missile_jitter_timer == 0:
                                self.big_missile_jitter = False
                                self.big_missile_active = True  # 急加速ON
                                pyxel.play(0, 13)
                        
                        # ビッグミサイル(急加速)
                        if self.big_missile_active:
                            self.big_missile_x += (self.rx + 8 - self.big_missile_x) * 0.2
                            self.big_missile_y += (self.ry + 8 - self.big_missile_y) * 0.2
                            # 当たり判定
                            if abs(self.big_missile_x - (self.rx + 8)) < 10 and abs(self.big_missile_y - (self.ry + 8)) < 10:
                                self.big_missile_active = False # ミサイル消える
                                self.big_missile_hit_timer = 64 # 点滅タイマー
                            
                        if self.big_missile_hit_timer > 0:
                            self.big_missile_hit_timer -= 1
                        
                        # 第2攻撃フェーズ(ビッグミサイル命中後)
                        if self.big_missile_hit_timer == 0 and not self.big_missile_active and self.big_missile_fired and not self.attack2_fired:
                            self.attack2_timer += 1
                            if self.attack2_timer > 60:
                                if self.attack2_shot_count < 3:
                                    self.attack2_shot_timer += 1
                                    if self.attack2_shot_timer % 3 == 0:
                                        pyxel.play(0, 14)
                                    bx = 128
                                    by = 58
                                    dx = (bx - (self.rx + 8)) * 0.1
                                    dy = (by - (self.ry + 8)) * 0.1
                                    self.attack2_missiles.append([self.rx + 8, self.ry + 8, dx, dy])
                                    self.attack2_shot_count += 1
                                elif self.attack2_shot_count == 3:
                                    self.attack2_fired = True
                        
    
                        # ミサイル移動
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
                            
                        # special_missile発動
                        if self.attack2_flash_timer == 0 and len(self.attack2_missiles) == 0 and self.attack2_fired and not self.special_missile_fired :
                            self.special_timer += 1
                            if self.special_timer > 60:
                                self.special_shot_timer += 1
                                if self.special_shot_timer % 3 == 0:
                                    if self.special_shot_count == 0:
                                        pyxel.play(0, 15)
                                    if self.special_shot_count < 9:
                                        self.special_missiles.append([
                                            self.rx + 8,  # 自機の中心x
                                            self.ry + 8,  # 自機の中心y
                                            0,            # dx=0 (横移動なし)
                                            -6            # dy = -6一直線
                                        ])
                                        self.special_shot_count += 1
                                        
                        
                        # 9発撃ち終わったらフラグを立てる
                        if self.special_shot_count >= 9 and not self.special_missile_fired:
                            self.special_missile_fired = True
                        
                        # ボスへの当たり判定 命中して消えたら光る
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
                            
                        # ファイナルミサイル発動(スペシャルの点滅が終わったら)
                        if self.special_flash_done and self.special_flash_timer == 0 and not self.final_missile_jitter and not self.final_missile_active and not self.final_missile_hit:
                            self.final_missile_jitter = True
                            self.final_missile_jitter_timer = 60
                            pyxel.play(0, 16)
                            
                        if self.final_missile_jitter_timer > 0:
                            self.final_missile_jitter_timer -= 1
                            self.boss_dodge_x += random.uniform(-2, 2)
                            self.boss_dodge_x = max(-40, min(40, self.boss_dodge_x)) # 動きすぎないように制限
                            if self.final_missile_jitter_timer == 0:
                                self.final_missile_jitter = False
                                self.boss_dodge_x = 0
                                self.final_missile_active = True # レーザー発射フェーズ
                                self.final_missile_timer = 60
                                pyxel.play(0, 17)
                                
                        if self.final_missile_timer > 0:
                            self.final_missile_timer -= 1
                            if self.final_missile_timer == 0:
                                self.final_missile_active = False
                                
                                self.final_missile_hit = True # 命中
                                self.boss_exploding = True    # 爆発演出
                                self.explosion_timer = 40     # 爆発の表示時間
                                pyxel.play(0, 18)
                                if self.boss_bgm_playing:
                                    pyxel.stop(2)
                                    pyxel.stop(3)
                                    self.boss_bgm_playing = False
                        # 爆発
                        if self.boss_exploding:
                            self.explosion_timer -= 1
                            if self.explosion_timer == 0:
                                self.boss_exploding = False
                                self.boss_visible = False # ボスの絵を消す
                                self.scene = "ending"
                                self.ending_start_frame = pyxel.frame_count
                                
        elif self.scene == "ending":
            if self.ending_start_frame == 0:
                self.ending_start_frame = pyxel.frame_count # エンディング開始の瞬間を記録
                self.rx = 128 - 8
                self.ry = 200 - 8
                self.warping = False
                self.warp_speed = 4 # 加速を最初からやり直す
            
            elapsed = pyxel.frame_count - self.ending_start_frame
            # 加速フェーズ()
            if elapsed < 64:
                self.warp_speed += 0.5
            elif elapsed < 210:
                if elapsed == 64:
                    pyxel.play(0, 19)
                # 前進フェーズ ボス位置に向かって移動しながら縮小
                progress = (elapsed - 64) / 90
                target_x = 128 - 8
                target_y = 64 - 8
                self.rx += (target_x - self.rx) * 0.05
                self.ry += (target_y - self.ry) * 0.05
                self.player_scale = 1.0 - progress
            elif elapsed < 330:
                # テキスト表示フェイズ
                pass
            elif elapsed >= 330:
                self.reset_game()
                self.scene = "title"
                self.title_start_frame = pyxel.frame_count
                self.ending_start_frame = 0 
                                                
    def draw(self):
        pyxel.cls(0)
        for star in self.stars:
            z = star[2]
            # 画面中心を原点として投影
            sx = int(star[0] / z * 128) + 128
            sy = int(star[1] / z * 128) + 128
            
            # 画面内かチェック
            if 0 <= sx < 256 and 0 <= sy < 256:
                # zが小さいほど明るく大きく
                if z < 64:
                    pyxel.pset(sx, sy, 7)  # 白
                elif z < 128:
                    pyxel.pset(sx, sy , 6) # 水色
                else:
                  pyxel.pset(sx, sy, 5)    # 暗い
                  
        # シーンごとの描画
        # タイトル
        if self.scene == "title":
            title = "STAR TRIP"
            tx = (256 - len(title) * 4) // 2
            ty = 256 // 2 - 10
            pyxel.text(tx + 1, ty + 1, title, 1) # 影
            pyxel.text(tx, ty, title, 7)
            pyxel.trib(tx + 20, ty - 20, tx - 90, ty + 40, tx + 120, ty + 40, 6)
            
            # サブタイトル 
            if pyxel.frame_count % 10 < 8:
                sub = "INTO THE STARS"
                sx2 = (256 - len(sub) * 4) // 2
                sy2 = 256 // 2 + 12
                pyxel.text(sx2, sy2, sub, 10)
                
        # ゲーム画面
        elif self.scene == "game":
            pyxel.text(15, 10, "DEMO MODE", 8)
            pyxel.text(15, 12, "DEMO MODE", 7)
            self.draw_player(self.rx + 8, self.ry + 8)
            
            if self.elapsed < 90:
                start_title = "TRIP ON"
                tx = (256 - len(start_title) * 4) // 2
                ty = 256 // 2 - 30
                pyxel.text(tx + 1, ty + 1, start_title, 1)
                pyxel.text(tx, ty, start_title, 8)
            elif self.elapsed > 120:
                for enemy in self.enemies:
                    # 投影の計算
                    z = enemy[2]
                    if z <= 0:
                        continue  # z が0以下ならスキップ
                    sx = int(enemy[0] / z * 128) + 128
                    sy = int(enemy[1] / z * 128) + 128
                    # サイズもzから計算
                    size = max(2, int(64 / z * 8))
                    # 画面内チェック
                    if 0 <= sx < 256 and 0 <= sy < 256:
                        self.draw_enemy(sx, sy, size)
                   
                    
                # ターン5から●を表示
                if self.turn >= 5 and not self.enemy2_gone:
                    z = self.enemy2_z
                    # 突進中はジジジなし
                    if self.enemy2_rush:
                        shake = 0
                    else:
                        # ジジジ
                        shake = int(math.sin(pyxel.frame_count * 1.5) * 1.5)   
                    bx = int(self.enemy2_x / z * 128) + 128 + shake
                    by = int(self.enemy2_y / z * 128) + 128
                    r = max(3, int(128 / z * 10))
                    pyxel.circ(bx, by, r, 12)
                    
                    
                    
                    # ミサイル描画 敵
                    for missile in self.missiles:
                        z = missile[2]
                        if z <= 0:
                            continue
                        mx = int(missile[0] / z * 128) + 128
                        my = int(missile[1] / z * 128) + 128
                        size = max(1, int(64 / z * 4))
                        if 0 <= mx < 256 and 0 <= my < 256:
                            # △弾
                            pyxel.tri(mx, my - size, mx - size, my + size, mx + size, my + size, 8)
                            
                    # ミサイル描画 自機
                    for missile in self.player_missiles:
                        mx = int(missile[0])
                        my = int(missile[1]) 
                        size = 3
                        if 0 <= mx < 256 and 0 <= my < 256:
                            pyxel.tri(mx, my - size, mx - size, my+ size, mx + size, my + size, 9)
                            
                    if self.flash_timer > 0:
                        if self.flash_timer % 4 < 2:
                            pyxel.cls(8)
                        else:
                            pyxel.cls(0)
                            
                    if self.flash_timer2 > 0:
                        if self.flash_timer2 % 4 < 2:
                            pyxel.cls(12)
                        else:
                            pyxel.cls(7)
                            
                if self.enemy2_gone:
                    elapsed_gone = pyxel.frame_count - self.gone_frame
                    if elapsed_gone > 60:
                        warning = "WARNING"
                        tx = (256 - len(warning) * 4) // 2
                        ty = 256 // 2
                        if pyxel.frame_count % 40 < 20 and self.warp_speed > 4:
                            pyxel.text(tx + 1, ty + 1, warning, 1)
                            pyxel.text(tx, ty, warning, 8)
                     
                    # ボス       
                    if self.warp_speed <= 4:
                        if self.boss_visible:
                            if self.final_missile_jitter:
                                pyxel.blt(128 - 8 + int(self.boss_dodge_x), 58, 0, 0, 1, 16, 15, 0)
                            else:
                                pyxel.blt(128-8, 58, 0, 0, 1, 16, 15, 0)
                            
                            # ボス名前表示(出現から2秒)
                            elapsed_boss = pyxel.frame_count - self.boss_visible_frame
                            if elapsed_boss < 120:
                                name = "Boss : Don Carlos"
                                pyxel.text(131, 78, name, 1)
                                pyxel.text(130, 77, name, 7)
                                
                            
                            # # 自機側のチャージ演出(ここに移動)
                            # if self.final_missile_jitter:
                            #     size = self.get_change_size(self.final_missile_jitter_timer)
                            #     self.draw_final_charge(self.rx + 8, self.ry - 8, size)
                                
                            for missile in self.boss_missiles:
                                mx = int(missile[0])
                                my = int(missile[1])
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    size = max(2, missile[1] / 20)
                                    pyxel.circb(mx, my, size, 10)
                                    pyxel.circb(mx, my, size + 1, 14)
                            
                            for missile in self.player_missiles2:
                                mx = int(missile[0])
                                my = int(missile[1])
                                size = 3
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    pyxel.tri(mx, my - size, mx - size, my + size, mx + size, my + size, 9)
                            # ブーメラン描画
                            if self.boomerang_active:
                                # y座標が大きいほど大きくなる
                                size = max(4, int(self.boomerang_y / 10))
                                
                                self.draw_boomerang(int(self.boomerang_x), int(self.boomerang_y), size)
                            if self.boss_flash_timer > 0:
                                if self.boss_hp == 0:
                                    if self.boss_flash_timer % 4 < 2:
                                        pyxel.cls(2)
                                    else:
                                        pyxel.cls(0)
                                else:
                                    pyxel.cls(2)
                            
                            if self.player_damage_timer > 0:
                                if self.player_damage_timer % 4 < 2:
                                    pyxel.cls(8)
                                else:
                                    pyxel.cls(0)
                            
                            if self.big_missile_jitter:
                                shake = int(math.sin(pyxel.frame_count * 3)*3)
                                size = 10
                                self.draw_big_missile(int(self.big_missile_x) + shake, int(self.big_missile_y), size)
                                
                            if self.big_missile_active:
                                size = max(8, int(self.big_missile_y / 10))
                                self.draw_big_missile(int(self.big_missile_x), int(self.big_missile_y), size)
                            
                            if self.big_missile_hit_timer > 0:
                                if self.big_missile_hit_timer % 8 < 4:
                                    pyxel.cls(8)
                                else:
                                    pyxel.cls(0)
                            
                            # 第２攻撃ミサイル
                            for missile in self.attack2_missiles:
                                mx = int(missile[0])
                                my = int(missile[1])
                                size = 3
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    pyxel.tri(mx, my - size, mx - size, my + size, mx + size, my + size, 9)
                            
                            if self.attack2_flash_timer > 0:
                                if self.attack2_flash_timer % 4 < 2:
                                    pyxel.cls(2)
                                else:
                                    pyxel.cls(0)
                            
                            # スペシャルミサイル描画
                            # for i in range(len(self.special_missiles) - 1):
                            #     x1 = int(self.special_missiles[i][0])
                            #     y1 = int(self.special_missiles[i][1])
                            #     x2 = int(self.special_missiles[i + 1][0])
                            #     y2 = int(self.special_missiles[i + 1][1])
                            #     pyxel.line(x1, y1, x2, y2, 7)
                                
                            for missile in self.special_missiles:
                                mx = int(missile[0])
                                my = int(missile[1])
                                size = 3
                                if 0 <= mx < 256 and 0 <= my < 256:
                                    pyxel.tri(mx, my - size, mx - size, my + size, mx + size, my + size, 9)                 
                        elif self.boss_appear_timer > 0:
                            # 点滅表示
                            if self.boss_appear_timer % 4 < 2:
                                pyxel.blt(128 - 8, 58, 0, 0, 1, 16, 15, 0)
                        
                        if self.special_flash_timer > 0:
                           if self.special_flash_timer % 4 < 2:
                               pyxel.cls(2)
                           else:
                               pyxel.cls(0)
                        
                        # 自機側のチャージ演出(ここに移動)
                        if self.final_missile_jitter:
                            size = self.get_change_size(self.final_missile_jitter_timer)
                            self.draw_final_charge(self.rx + 8, self.ry - 8, size)
                        
                        # ファイナルミサイル(レーザー発射)
                        if self.final_missile_active:
                            x1, y1 = self.rx + 8, self.ry + 8
                            x2, y2 = 128, 64 # ボス位置へ
                            
                            # 芯
                            pyxel.line(x1, y1, x2, y2, 7)
                            # 中間
                            pyxel.line(x1 - 1, y1, x2 - 1, y2, 12)
                            pyxel.line(x1 - 2, y1, x2 - 2, y2, 12)
                            pyxel.line(x1 + 1, y1, x2 + 1, y2, 12)
                            pyxel.line(x1 + 2, y1, x2 + 2, y2, 12)
                        
                        # ボス爆発
                        if self.boss_exploding:
                            self.draw_explosion(128 - 2, 58, self.explosion_timer)
                            
        elif self.scene == "ending":
            elapsed = pyxel.frame_count - self.ending_start_frame
            if elapsed < 120:
                self.draw_player(self.rx + 8, self.ry + 8)
            else:
                self.draw_player_ending(self.rx + 8, self.ry + 8, self.player_scale)
            if elapsed >= 200:
                text = "UNTIL THE NEXT STAR TRIP "
                tx = (256 - len(text) * 4) // 2
                ty = 256 // 2
                pyxel.text(tx + 1, ty + 1, text, 1) # 影
                pyxel.text(tx, ty, text, 7)
            
                            
                            
                                      
    def draw_enemy(self, cx, cy, size):
        # 上の三角
        pyxel.tri(cx, cy-size, cx-size, cy, cx+size, cy, 10)
        # 下の三角
        pyxel.tri(cx-size, cy, cx+size, cy, cx, cy+size, 10)
    
    def draw_player(self, cx, cy):
         # 胴体（小さめの六角形っぽく）
        pyxel.tri(cx, cy - 8, cx - 4, cy, cx + 4, cy, 5)
        pyxel.tri(cx - 4, cy, cx + 4, cy, cx, cy + 4, 5)
        
        # 左翼（横に大きく広がる）
        pyxel.tri(cx - 4, cy - 2, cx - 22, cy + 4, cx - 4, cy + 4, 7)
        # 右翼
        pyxel.tri(cx + 4, cy - 2, cx + 4, cy + 4, cx + 22, cy + 4, 7)
        
        # 左翼先端シャープライン
        pyxel.line(cx - 22, cy + 4, cx - 16, cy - 2, 13)
        # 右翼先端シャープライン
        pyxel.line(cx + 22, cy + 4, cx + 16, cy - 2, 13)
        
        # エンジン噴射口（オレンジの炎）
        pyxel.tri(cx - 3, cy + 4, cx + 3, cy + 4, cx, cy + 14, 9)
        pyxel.tri(cx - 2, cy + 4, cx + 2, cy + 4, cx, cy + 10, 10)
    
    def draw_boomerang(self, cx, cy, size):
        if pyxel.frame_count % 4 < 2:
            # 横向き
            pyxel.rect(cx - size, cy - size // 4, size * 2, size // 2, 10)
            pyxel.rectb(cx - size, cy - size // 4, size * 2 + 1, size // 2, 7)
        else:
            # 縦向き
            pyxel.rect(cx - size // 4, cy - size, size // 2, size * 2,  10)
            pyxel.rectb(cx - size // 4, cy - size, size // 2, size * 2 + 1, 7)
    
    def draw_big_missile(self, cx, cy, size):
        pyxel.circ(cx, cy, size, 10)
        pyxel.rect(cx - 20, cy - 1, 40, 3, 2) # 横
        pyxel.rect(cx - 1, cy - 20, 3, 40, 2) # 縦
    
    def draw_final_charge(self, cx, cy, size):
        pyxel.circ(cx, cy, size, 12)
        pyxel.circb(cx, cy, size + 2, 7)
        for angle in (0, 90, 180, 270):
            rad = math.radians(angle)
            dx = int(math.cos(rad) * (size + 6))
            dy = int(math.sin(rad) * (size + 6))
            pyxel.line(cx, cy, cx + dx, cy + dy, 12)
    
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
        size = max(1, 64 - timer) # timerが減るほど大きくなる
        # 中心
        pyxel.circ(cx, cy, size // 2, 2)
        # 外側
        pyxel.circb(cx, cy, size - 3, 2)
        pyxel.circb(cx, cy, size, 8)
        pyxel.circb(cx, cy, size + 3, 9)
        # 破片
        for i in range(16):
            angle = i * math.pi / 8
            dx = int(math.cos(angle) * size * 1.5)
            dy = int(math.sin(angle) * size * 1.5)
            pyxel.pset(cx + dx, cy + dy, 9)
    
    def draw_player_ending(self, cx, cy, scale):
        size = int(8 * scale)     # scale=1.0 - 0に近づくほど小さくなる
        if size <= 0:
            return  # 小さすぎたら何も描かない
        pyxel.tri(cx, cy - size, cx - size, cy + size, cx + size, cy + size, 7)
    
    def reset_game(self):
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
        
        # 音関連
        self.warning_sound_done = False
        self.boss_bgm_playing = False
            
App()


