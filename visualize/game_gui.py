"""Giao diện chơi Tic-Tac-Toe (3x3) và Gomoku (10x10) với các agent của nhóm.

Chạy từ thư mục gốc của repo:
    python -m visualize.game_gui

- Chọn bàn cờ và người cầm X / O (Người chơi hoặc một agent).
  Hai bên đều là agent -> AI tự đấu với nhau (dùng để demo).
- Sau mỗi nước của MCTS/PUCB, các ô được tô theo số lần thăm N ở nút gốc:
  ô càng đỏ càng được thăm nhiều; nước được chọn là ô có N lớn nhất.
- Agent chạy ở luồng riêng nên cửa sổ không bị treo khi AI đang nghĩ.

Cần tkinter (có sẵn trong Python) và Pillow (đi kèm matplotlib trong requirements.txt)
để vẽ hình tròn khử răng cưa. Chỉ gọi code trong src/, không sửa file nào khác.
"""
import queue
import threading
import time
import tkinter as tk

from PIL import Image, ImageDraw, ImageTk

from src.game import Game
from src.mcts import MCTS_Agent
from src.minimax import Minimax_Agent

BOARDS = [("3 × 3", "3 quân thắng", 3, 3), ("10 × 10", "5 quân thắng", 10, 5)]
HUMAN = "Người chơi"
PLAYERS = [HUMAN, "Alpha-Beta", "MCTS", "MCTS heuristic", "PUCB"]
ITERATIONS = [200, 500, 1000, 2000, 5000]
SYMBOL = {1: "X", -1: "O"}

# Bảng màu giống bộ slide
BG, CARD, CARD_HI = "#111418", "#181C22", "#232931"
LINE, LINE_STRONG = "#2A3038", "#4A515C"
TEXT, MUTED, DIM = "#F2F3F5", "#8A939F", "#5E6672"
RED, RED_HI = "#E0482F", "#EE5C44"

# Bố cục theo đơn vị cơ sở (nhân với hệ số DPI khi vẽ)
W, H = 1140, 810
CARD_BOX = (28, 28, 716, 716)
GX, GY, GS = 76, 76, 616          # vùng lưới cờ
PX, PW = 752, 360                 # bảng điều khiển bên phải


def make_agent(name, game, iterations):
    """Cùng cấu hình như các thí nghiệm: 10x10 dùng bán kính r = 1, PUCB dùng r = None."""
    big = game.size > 3
    if name == HUMAN:
        return None
    if name == "Alpha-Beta":
        return Minimax_Agent(game, use_alpha_beta=True,
                             max_depth=3 if big else None, radius=1 if big else None)
    if name == "MCTS":
        return MCTS_Agent(game, iterations=iterations, radius=1 if big else None)
    if name == "MCTS heuristic":
        return MCTS_Agent(game, iterations=iterations, radius=1 if big else None,
                          rollout_type="heuristic")
    if name == "PUCB":
        return MCTS_Agent(game, iterations=iterations, uct_variant="pucb")
    raise ValueError(f"Unknown player: {name}")


def win_line(game, board, r, c):
    """Các ô của đường thắng đi qua (r, c), sắp theo hướng; None nếu không thắng."""
    p = board[r][c]
    if p == 0:
        return None
    for dr, dc in game.DIRECTIONS:
        cells = [(r, c)]
        for s in (1, -1):
            nr, nc = r + s * dr, c + s * dc
            while 0 <= nr < game.size and 0 <= nc < game.size and board[nr][nc] == p:
                cells.append((nr, nc))
                nr, nc = nr + s * dr, nc + s * dc
        if len(cells) >= game.win_length:
            return sorted(cells)
    return None


def root_visits(agent):
    """{action: N} của các con ở nút gốc sau lần tìm kiếm gần nhất (chỉ MCTS/PUCB)."""
    root = getattr(agent, "root", None)
    return {ch.action: ch.N for ch in root.childrens} if root is not None else {}


def blend(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def rgba(hexc, a=255):
    return int(hexc[1:3], 16), int(hexc[3:5], 16), int(hexc[5:7], 16), a


def spaced(text):
    """Giãn chữ cho nhãn in hoa (Tk không hỗ trợ letter-spacing)."""
    return " ".join(text)


def ease_out_back(x):
    return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2


class App:
    SS = 4  # vẽ ở độ phân giải gấp 4 rồi thu nhỏ = khử răng cưa

    def __init__(self, root, scale=1.0):
        self.root, self.S = root, scale
        root.title("Tic-Tac-Toe AI · Minimax, MCTS, PUCB")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.cv = tk.Canvas(root, width=self.s(W), height=self.s(H), bg=BG, highlightthickness=0)
        self.cv.pack()
        self.sprites = {}
        self.results = queue.Queue()
        self.token = 0                      # tăng mỗi ván mới; kết quả cũ bị bỏ qua
        self.board_idx = 0
        self.names = {1: HUMAN, -1: "MCTS"}
        self.iterations = 1000
        self.show_heat = True
        self.score = {1: 0, 0: 0, -1: 0}
        self.hits, self.hot, self.hover = [], None, None
        self.anim, self.dots = None, 0
        self.cv.bind("<Button-1>", lambda e: self.click(e.x, e.y))
        self.cv.bind("<Motion>", lambda e: self.motion(e.x, e.y))
        self.cv.bind("<Leave>", lambda e: self.motion(-1, -1))
        self.root.after(50, self.poll)
        self.root.after(350, self.tick)
        self.new_game()

    # ---------------- units & sprites ----------------
    def s(self, v):
        return round(v * self.S)

    def font(self, size, weight="normal", family="Segoe UI"):
        return (family, -self.s(size), weight)   # cỡ âm = pixel, không phụ thuộc DPI của Tk

    def sprite(self, key, w, h, paint):
        k = (key, w, h)
        if k not in self.sprites:
            K = self.SS
            im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))
            paint(ImageDraw.Draw(im), K)
            self.sprites[k] = ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS))
        return self.sprites[k]

    def rrect(self, w, h, r, fill, outline=None):
        def paint(d, K):
            d.rounded_rectangle((0, 0, w * K - 1, h * K - 1), radius=r * K, fill=rgba(fill),
                                outline=rgba(outline) if outline else None, width=K if outline else 0)
        return self.sprite(("rr", r, fill, outline), w, h, paint)

    def disc(self, d, color, alpha=255):
        return self.sprite(("disc", color, alpha), d, d,
                           lambda dr, K: dr.ellipse((0, 0, d * K - 1, d * K - 1), fill=rgba(color, alpha)))

    def stone(self, player, d, alpha=255):
        if player == 1:
            return self.disc(d, TEXT, alpha)

        def paint(dr, K):
            wd = max(2, round(d * 0.1)) * K
            dr.ellipse((0, 0, d * K - 1, d * K - 1), outline=rgba(TEXT, alpha), width=wd)
        return self.sprite(("ring", alpha), d, d, paint)

    def line_sprite(self, p0, p1, lw, color):
        (x0, y0), (x1, y1) = p0, p1
        bx, by = min(x0, x1) - lw, min(y0, y1) - lw
        w, h = int(abs(x1 - x0) + 2 * lw) + 1, int(abs(y1 - y0) + 2 * lw) + 1
        K = self.SS
        im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        a, b = ((x0 - bx) * K, (y0 - by) * K), ((x1 - bx) * K, (y1 - by) * K)
        d.line([a, b], fill=rgba(color), width=int(lw * K))
        for cx, cy in (a, b):  # đầu tròn
            r = lw * K / 2
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(color))
        return ImageTk.PhotoImage(im.resize((w, h), Image.LANCZOS)), bx, by

    def text(self, x, y, txt, size, color, weight="normal", family="Segoe UI", anchor="nw", tag="panel"):
        return self.cv.create_text(self.s(x), self.s(y), text=txt, fill=color, anchor=anchor,
                                   font=self.font(size, weight, family), tags=tag)

    def image(self, x, y, img, tag, anchor="nw"):
        self.cv.create_image(x, y, image=img, anchor=anchor, tags=tag)

    # ---------------- game flow ----------------
    def new_game(self, reset_score=False):
        if reset_score:
            self.score = {1: 0, 0: 0, -1: 0}
        self.token += 1
        _, _, n, k = BOARDS[self.board_idx]
        self.game = Game(n, k)
        self.state = self.game.initial_state()
        self.last, self.line, self.line_img, self.heat = None, None, None, {}
        self.over, self.thinking, self.anim = False, False, None
        self.status, self.info = "", ""
        self.agents = {p: make_agent(self.names[p], self.game, self.iterations) for p in (1, -1)}
        self.redraw()
        self.next_turn()

    def turn_text(self, p):
        if self.agents[p] is None:
            return f"Lượt của bạn ({SYMBOL[p]}) — bấm vào một ô trống"
        return f"{self.names[p]} ({SYMBOL[p]}) đang suy nghĩ"

    def next_turn(self):
        if self.over:
            return
        p = self.state[1]
        self.status = self.turn_text(p)
        if self.agents[p] is not None:
            self.thinking = True
            threading.Thread(target=self.worker, args=(self.token, self.agents[p], self.state),
                             daemon=True).start()
        self.draw_status()

    def worker(self, token, agent, state):
        try:
            t0 = time.perf_counter()
            move = agent.best_move(state)
            self.results.put((token, move, time.perf_counter() - t0, root_visits(agent), None))
        except Exception as e:  # hiện lỗi thay vì im lặng
            self.results.put((token, None, 0.0, {}, e))

    def poll(self):
        while not self.results.empty():
            token, move, dt, visits, err = self.results.get()
            if token != self.token:
                continue
            self.thinking = False
            if err is not None:
                self.over, self.status, self.info = True, "Agent gặp lỗi", repr(err)
                self.draw_status()
                continue
            self.play(move, dt, visits)
        self.root.after(50, self.poll)

    def tick(self):  # hiệu ứng "đang suy nghĩ..."
        self.dots = (self.dots + 1) % 4
        if self.thinking:
            self.draw_status()
        self.root.after(350, self.tick)

    def play(self, move, dt=None, visits=None):
        mover = self.state[1]
        self.state = self.game.next_state(self.state, move)
        self.last, self.heat, self.hover = move, (visits or {}), None
        if dt is not None:
            self.info = f"{self.names[mover]} ({SYMBOL[mover]}) đi {move} sau {dt:.2f} s"
            if visits:
                self.info += f"  ·  ô được chọn có N = {max(visits.values())} / {sum(visits.values())} lượt thăm"
        else:
            self.info = f"Bạn ({SYMBOL[mover]}) đi {move}"
        winner = self.game.get_winner(self.state, move)
        if winner is not None:
            self.over = True
            self.line = win_line(self.game, self.state[0], *move)
            self.score[winner] += 1
            self.status = f"{self.names[mover]} ({SYMBOL[mover]}) thắng!"
            cell = self.s(GS) / self.game.size
            self.line_img = self.line_sprite(self.center(*self.line[0]), self.center(*self.line[-1]),
                                             max(self.s(5), cell * 0.09), RED)
        elif self.game.is_full(self.state):
            self.over = True
            self.score[0] += 1
            self.status = "Hòa"
        else:  # đổi ngay dòng trạng thái sang lượt kế tiếp
            self.status = self.turn_text(self.state[1])
        self.anim = (move, time.perf_counter())
        self.animate()
        self.draw_panel()
        self.draw_status()
        if not self.over:
            token = self.token  # nghỉ một nhịp để xem được khi AI tự đấu
            self.root.after(260, lambda: token == self.token and self.next_turn())

    def animate(self):
        self.draw_board()
        if self.anim and time.perf_counter() - self.anim[1] < 0.18:
            self.root.after(15, self.animate)
        else:
            self.anim = None
            self.draw_board()

    # ---------------- controls ----------------
    def set_board(self, i):
        if i != self.board_idx:
            self.board_idx = i
            self.new_game(reset_score=True)

    def set_player(self, p, name):
        if self.names[p] != name:
            self.names[p] = name
            self.new_game(reset_score=True)

    def set_iterations(self, v):
        self.iterations = v
        for a in self.agents.values():  # áp dụng ngay, không cần ván mới
            if isinstance(a, MCTS_Agent):
                a.iterations = v
        self.draw_panel()

    def toggle_heat(self):
        self.show_heat = not self.show_heat
        self.draw_board()
        self.draw_panel()

    def swap(self):
        self.names = {1: self.names[-1], -1: self.names[1]}
        self.new_game(reset_score=True)

    def human_turn(self):
        return not self.over and not self.thinking and self.agents[self.state[1]] is None

    def cell_at(self, x, y):
        n, gx, gy, gs = self.game.size, self.s(GX), self.s(GY), self.s(GS)
        if gx <= x < gx + gs and gy <= y < gy + gs:
            cell = gs / n
            return int((y - gy) // cell), int((x - gx) // cell)
        return None

    def center(self, r, c):
        cell = self.s(GS) / self.game.size
        return self.s(GX) + (c + 0.5) * cell, self.s(GY) + (r + 0.5) * cell

    def hit_at(self, x, y):
        for i, (x0, y0, x1, y1, _) in enumerate(self.hits):
            if x0 <= x <= x1 and y0 <= y <= y1:
                return i
        return None

    def click(self, x, y):
        i = self.hit_at(x, y)
        if i is not None:
            self.hits[i][4]()
            return
        rc = self.cell_at(x, y)
        if rc and self.human_turn() and self.state[0][rc[0]][rc[1]] == 0:
            self.play(rc)

    def motion(self, x, y):
        hot = self.hit_at(x, y)
        rc = self.cell_at(x, y)
        hover = rc if rc and self.human_turn() and self.state[0][rc[0]][rc[1]] == 0 else None
        self.cv.configure(cursor="hand2" if hot is not None or hover else "")
        if hot != self.hot:
            self.hot = hot
            self.draw_panel()
        if hover != self.hover:
            self.hover = hover
            self.draw_board()

    # ---------------- drawing ----------------
    def redraw(self):
        self.draw_board()
        self.draw_panel()
        self.draw_status()

    def draw_board(self):
        cv, s = self.cv, self.s
        cv.delete("board")
        x0, y0, x1, y1 = (s(v) for v in CARD_BOX)
        self.image(x0, y0, self.rrect(x1 - x0, y1 - y0, s(18), CARD), "board")
        n = self.game.size
        gx, gy, gs = s(GX), s(GY), s(GS)
        cell = gs / n

        if self.heat and self.show_heat:
            top = max(self.heat.values())
            inset, rad = (s(3), s(6)) if n > 3 else (s(12), s(16))
            tile = round(cell - 2 * inset)
            for (r, c), v in self.heat.items():
                t = 0.05 + 0.6 * (v / top) ** 2  # bình phương để ô N lớn nổi bật
                t = round(t * 24) / 24  # 24 mức màu: bộ đệm hình không phình ra theo thời gian
                cx, cy = gx + c * cell, gy + r * cell
                self.image(cx + inset, cy + inset, self.rrect(tile, tile, rad, blend(CARD, RED, t)), "board")
                if (r, c) != self.last:  # ô vừa đi có quân che; N của nó nằm ở dòng trạng thái
                    cv.create_text(cx + cell - inset - s(5), cy + cell - inset - s(4), text=str(v), anchor="se",
                                   fill=TEXT if t > 0.3 else MUTED, tags="board",
                                   font=self.font(10 if n > 3 else 14, family="Consolas"))

        if n == 3:  # dấu # đậm như slide
            for i in (1, 2):
                p = gx + i * cell
                q = gy + i * cell
                cv.create_line(p, gy + s(8), p, gy + gs - s(8), fill=LINE_STRONG, width=s(6),
                               capstyle="round", tags="board")
                cv.create_line(gx + s(8), q, gx + gs - s(8), q, fill=LINE_STRONG, width=s(6),
                               capstyle="round", tags="board")
        else:
            for i in range(n + 1):
                cv.create_line(gx + i * cell, gy, gx + i * cell, gy + gs, fill=LINE, tags="board")
                cv.create_line(gx, gy + i * cell, gx + gs, gy + i * cell, fill=LINE, tags="board")
        for i in range(n):  # toạ độ (hàng, cột) để đọc dòng trạng thái
            cv.create_text(gx + (i + 0.5) * cell, gy - s(20), text=str(i), fill=DIM,
                           font=self.font(12, family="Consolas"), tags="board")
            cv.create_text(gx - s(22), gy + (i + 0.5) * cell, text=str(i), fill=DIM,
                           font=self.font(12, family="Consolas"), tags="board")

        full = max(4, round(cell * (0.62 if n == 3 else 0.7)))
        for r in range(n):
            for c in range(n):
                p = self.state[0][r][c]
                if p == 0:
                    continue
                d = full
                if self.anim and self.anim[0] == (r, c):
                    x = min(1.0, (time.perf_counter() - self.anim[1]) / 0.18)
                    d = max(4, round(full * (0.5 + 0.5 * ease_out_back(x))))
                cx, cy = self.center(r, c)
                self.image(cx, cy, self.stone(p, d), "board", anchor="center")
        if self.hover:
            cx, cy = self.center(*self.hover)
            self.image(cx, cy, self.stone(self.state[1], full, 70), "board", anchor="center")
        if self.last and not self.line:
            cx, cy = self.center(*self.last)
            self.image(cx, cy, self.disc(max(4, round(full * 0.26)), RED), "board", anchor="center")
        if self.line_img:
            img, bx, by = self.line_img
            self.image(bx, by, img, "board")

    def label(self, x, y, txt):
        self.text(x, y, spaced(txt), 11, MUTED, "bold")

    def add_hit(self, x, y, w, h, cb):
        self.hits.append((self.s(x), self.s(y), self.s(x + w), self.s(y + h), cb))
        return len(self.hits) - 1 == self.hot

    def chip(self, x, y, w, h, main, sub, selected, cb):
        hot = self.add_hit(x, y, w, h, cb)
        fill = TEXT if selected else (CARD_HI if hot else CARD)
        self.image(self.s(x), self.s(y), self.rrect(self.s(w), self.s(h), self.s(10), fill,
                                                     None if selected else LINE), "panel")
        fg = BG if selected else TEXT
        if sub:
            self.text(x + w / 2, y + h / 2 - 9, main, 16, fg, "bold", anchor="center")
            self.text(x + w / 2, y + h / 2 + 11, sub, 11, DIM if selected else MUTED, anchor="center")
        else:
            self.text(x + w / 2, y + h / 2, main, 13, fg, "bold" if selected else "normal", anchor="center")

    def row(self, x, y, w, h, txt, selected, cb):
        hot = self.add_hit(x, y, w, h, cb)
        if selected or hot:
            self.image(self.s(x), self.s(y), self.rrect(self.s(w), self.s(h), self.s(8),
                                                         CARD_HI if selected else CARD), "panel")
        if selected:
            self.cv.create_rectangle(self.s(x), self.s(y + 8), self.s(x + 3), self.s(y + h - 8),
                                     fill=RED, width=0, tags="panel")
        self.text(x + 16, y + h / 2, txt, 14, TEXT if selected else MUTED,
                  "bold" if selected else "normal", anchor="w")

    def button(self, x, y, w, h, txt, primary, cb):
        hot = self.add_hit(x, y, w, h, cb)
        fill = (RED_HI if hot else RED) if primary else (CARD_HI if hot else CARD)
        self.image(self.s(x), self.s(y), self.rrect(self.s(w), self.s(h), self.s(12), fill,
                                                     None if primary else LINE), "panel")
        self.text(x + w / 2, y + h / 2, txt, 15, TEXT, "bold", anchor="center")

    def draw_panel(self):
        cv, s = self.cv, self.s
        cv.delete("panel")
        self.hits = []
        x = PX
        self.text(x, 36, spaced("BTL TRÍ TUỆ NHÂN TẠO"), 11, RED, "bold")
        self.text(x, 54, "Tic-Tac-Toe AI", 36, TEXT, "bold", "Cambria")
        self.text(x, 104, "Minimax · Alpha-Beta · MCTS · PUCB", 14, MUTED)
        cv.create_line(s(x), s(138), s(x + PW), s(138), fill=LINE, tags="panel")

        self.label(x, 156, "BÀN CỜ")
        seg = (PW - 10) / 2
        for i, (name, sub, _, _) in enumerate(BOARDS):
            self.chip(x + i * (seg + 10), 176, seg, 54, name, sub, i == self.board_idx,
                      lambda i=i: self.set_board(i))

        self.label(x, 250, "NGƯỜI CHƠI")
        col = (PW - 14) / 2
        for j, p in enumerate((1, -1)):
            cx = x + j * (col + 14)
            self.image(s(cx + 8), s(282), self.stone(p, s(16)), "panel", anchor="center")
            self.text(cx + 24, 282, "X · đi trước" if p == 1 else "O · đi sau", 13, TEXT, "bold", anchor="w")
            for i, name in enumerate(PLAYERS):
                self.row(cx, 298 + i * 38, col, 34, name, self.names[p] == name,
                         lambda p=p, name=name: self.set_player(p, name))

        self.label(x, 500, "VÒNG LẶP MCTS MỖI NƯỚC")
        cw = (PW - 4 * 6) / 5
        for i, v in enumerate(ITERATIONS):
            self.chip(x + i * (cw + 6), 520, cw, 36, f"{v:,}".replace(",", "."), None,
                      v == self.iterations, lambda v=v: self.set_iterations(v))

        hot = self.add_hit(x, 572, PW, 30, self.toggle_heat)
        self.text(x, 587, "Tô màu ô theo số lần thăm N", 14, TEXT if hot else MUTED, anchor="w")
        tw, th = 46, 26
        tx, ty = x + PW - tw, 574
        self.image(s(tx), s(ty), self.rrect(s(tw), s(th), s(13), RED if self.show_heat else LINE_STRONG), "panel")
        kx = tx + (tw - th / 2 - 2 if self.show_heat else th / 2 + 2)
        self.image(s(kx), s(ty + th / 2), self.disc(s(th - 8), TEXT), "panel", anchor="center")

        self.button(x, 620, 236, 48, "Ván mới", True, self.new_game)
        self.button(x + 248, 620, PW - 248, 48, "⇄  Đổi bên", False, self.swap)

        self.image(s(x), s(686), self.rrect(s(PW), s(90), s(14), CARD), "panel")
        for i, (key, lab) in enumerate(((1, "X thắng"), (0, "Hòa"), (-1, "O thắng"))):
            cx = x + PW * (2 * i + 1) / 6
            self.text(cx, 704, lab, 12, MUTED, anchor="n")
            self.text(cx, 722, str(self.score[key]), 32, TEXT, "bold", "Cambria", anchor="n")

    def draw_status(self):
        self.cv.delete("status")
        x, y = CARD_BOX[0] + 4, 746
        who = None
        if self.over:
            who = self.state[1] * -1 if self.line else None
        else:
            who = self.state[1]
        tx = x
        if who is not None:
            self.image(self.s(x + 11), self.s(y + 12), self.stone(who, self.s(22)), "status", anchor="center")
            tx = x + 34
        msg = self.status + ("." * self.dots if self.thinking else "")
        self.text(tx, y, msg, 19, RED if self.line else TEXT, "bold", tag="status")
        self.text(x, y + 32, self.info, 13, MUTED, tag="status")


def enable_hidpi():
    try:  # chữ và hình sắc nét trên màn hình Windows có scale > 100%
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def make_root():
    enable_hidpi()
    root = tk.Tk()
    scale = root.winfo_fpixels("1i") / 96
    scale = min(scale, (root.winfo_screenheight() - 110) / H, (root.winfo_screenwidth() - 40) / W)
    return root, scale


def main():
    root, scale = make_root()
    App(root, scale)
    root.mainloop()


if __name__ == "__main__":
    main()
