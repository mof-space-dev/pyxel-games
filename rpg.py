import math
import pyxel

frame = 0
is_start = False
show_text = False
char_width = 0

text_y = 180
text_speed = 3
text_h = 18

current_line = 0
mode = "play"

TITLE_WAIT = 120
title_counter = 0
line_wait = 30
wait_counter = 0

# エンディング後の待機時間（180フレーム ≒ 約3秒）
END_WAIT = 180
end_counter = 0

LINES = [
    "line1.png", "line2.png", "line3.png", "line4.png", "line5.png", "line6.png",
    "line7.png", "line8.png", "line9.png", "line10.png", "line11.png", "line12.png",
    "line13.png", "line14.png", "line15.png", "line16.png"
]

pyxel.init(256, 256, title="きせきのほこら")
pyxel.load("my_sound.pyxres")

try:
    pyxel.image(0).load(0, 0, "title.png")
except Exception as e:
    print("LOAD ERROR:", e)

def show_line(line_filename):
    global char_width
    try:
        pyxel.image(1).load(0, 0, line_filename)
    except Exception as e:
        print("LINE LOAD ERROR:", e)
    char_width = 0

# 最初からやり直すためのリセット関数
def reset_game():
    global is_start, show_text, char_width, current_line, mode
    global title_counter, wait_counter, end_counter
    
    is_start = False
    show_text = False
    char_width = 0
    current_line = 0
    mode = "play"
    title_counter = 0
    wait_counter = 0
    end_counter = 0

def god(x, y):
    float_y = y + math.sin(frame * 0.08) * 3
    
    for r in range(12, 16, 2):
        pyxel.circb(x, float_y, r, 10)
    pyxel.circ(x, float_y, 5, 2)
    pyxel.pset(x - 2, float_y - 1, 0)
    pyxel.pset(x + 2, float_y - 1, 0)
    pyxel.rect(x - 3, float_y + 5, 6, 15, 2)

def update():
    global frame, is_start, show_text, char_width, current_line, mode
    global title_counter, wait_counter, end_counter

    frame += 1

    # タイトル画面待機
    if not is_start:
        title_counter += 1
        if title_counter >= TITLE_WAIT:
            is_start = True
            show_text = True
            current_line = 0
            show_line(LINES[current_line])
        return

    if mode == "play":
        full_width = pyxel.image(1).width
        if show_text and char_width < full_width:
            char_width += text_speed
            if frame % 4 == 0:
                pyxel.play(0, 0)
        else:
            wait_counter += 1
            if wait_counter >= line_wait:
                wait_counter = 0
                current_line += 1
                if current_line < len(LINES):
                    show_line(LINES[current_line])
                else:
                    mode = "end"

    elif mode == "end":
        # END画面で待機してタイトルに戻る
        end_counter += 1
        if end_counter >= END_WAIT:
            reset_game()

def draw():
    is_last_line = (mode == "play" and current_line == len(LINES) - 1)
    
    if is_last_line and (frame // 6) % 2 == 1:
        bg_color = 8  # 赤
    else:
        bg_color = 0  # 黒

    pyxel.cls(bg_color)

    if not is_start:
        pyxel.blt(40, 50, 0, 0, 0, 160, 120)
    else:
        god(120, 60)
        if mode == "play" and show_text:
            draw_w = min(char_width, 240)
            pyxel.blt(8, text_y, 1, 0, 0, draw_w, text_h, 0)
        elif mode == "end":
            pyxel.text(100, 120, "THE END", 7)

pyxel.run(update, draw)