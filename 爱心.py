import math
import os
import random
import threading
import time
import tkinter as tk

BG_COLOR = "#1a1027"
STICKER_COLORS = ["#ffbbd6", "#ffd1dc", "#c9f0ff", "#d8c0ff", "#ffe4b5", "#c1ffd7"]
STICKER_ACCENTS = ["#ff6fa5", "#f78fb3", "#ff93c4", "#b980ff", "#6ad3ff"]
try:
    import pygame
except ImportError:  # pragma: no cover
    pygame = None

SUB_MESSAGES = [
    "认真生活的你，超温柔",
    "抱抱你，一切都会好的",
    "再勇敢一点点，就会看到光啦",
    "世界偷偷偏爱发光的你",
    "星光为你盛放",
    "喝口水，继续可爱",
]
MAIN_MESSAGES = [
    "你已经很棒啦\n不需要再证明什么",
    "今天的微风替我抱了抱你",
    "闪闪发光的灵魂\n值得被温柔以待",
    "请把烦恼放进糖罐里\n慢慢化掉",
    "你的笑容\n让世界柔软了好几秒",
    "别怕，宇宙都在\n悄悄给你加油",
    "休息一下吧\n温柔也要留给自己",
    "抱紧希望\n星星就在前面",
]

SPAWN_INTERVAL = 500
STICKER_LIFETIME = 16000
FINAL_CONFIRM_DELAY = 20000  # 20秒后弹出确认框

# 音乐路径（相对路径）
current_dir = os.path.dirname(os.path.abspath(__file__))
MUSIC_PATH = os.path.join(current_dir, "标准录音 8.mp3")  # 留空则不播放


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i+2], 16) for i in range(0, 6, 2))


def blend_color(color: str, target: str, factor: float) -> str:
    factor = max(0.0, min(1.0, factor))
    cr, cg, cb = hex_to_rgb(color)
    tr, tg, tb = hex_to_rgb(target)
    r = int(cr + (tr - cr) * factor)
    g = int(cg + (tg - cg) * factor)
    b = int(cb + (tb - cb) * factor)
    return f"#{r:02x}{g:02x}{b:02x}"


def lighten(color: str, factor: float) -> str:
    return blend_color(color, "#ffffff", factor)


def darken(color: str, factor: float) -> str:
    return blend_color(color, "#000000", factor)


class WarmStickerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()  # 隐藏主窗口
        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()
        self.sticker_configs: list[dict] = []
        self.running = True
        self.confirm_shown = False  # 标记是否已显示确认框

        # 启动普通贴纸生成和动画
        self.root.after(0, self.animate)
        self.root.after(400, self.spawn_sticker)

        # 20秒后弹出确认框
        self.root.after(FINAL_CONFIRM_DELAY, self.show_confirm_frame)

    def spawn_sticker(self):
        # 已显示确认框，不再生成新贴纸
        if not self.running or self.confirm_shown:
            return

        width = random.randint(240, 320)
        height = random.randint(150, 210)
        max_x = max(0, self.screen_w - width - 40)
        max_y = max(0, self.screen_h - height - 60)
        pos_x = random.randint(20, max_x)
        pos_y = random.randint(20, max_y)

        sticker = tk.Toplevel(self.root)
        sticker.attributes("-topmost", True)
        sticker.overrideredirect(True)
        sticker.attributes("-alpha", 0.0)
        sticker.configure(bg=BG_COLOR)
        sticker.geometry(f"{width}x{height}+{pos_x}+{pos_y}")

        canvas = tk.Canvas(
            sticker,
            width=width,
            height=height,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        canvas.pack(fill="both", expand=True)

        base_color = random.choice(STICKER_COLORS)
        accent = random.choice(STICKER_ACCENTS)
        self._draw_sticker(canvas, width, height, base_color, accent)

        config = {
            "window": sticker,
            "width": width,
            "height": height,
            "x": pos_x,
            "y": pos_y,
            "phase": random.uniform(0, math.pi * 2),
            "amplitude": random.uniform(12, 26),
            "speed": random.uniform(1.8, 3.2),
        }
        self.sticker_configs.append(config)

        self._fade_in(sticker)
        # 不再自动销毁贴纸，让它们一直显示直到用户确认
        # sticker.after(STICKER_LIFETIME, lambda w=sticker: self._fade_out_and_destroy(w))

        self.root.after(SPAWN_INTERVAL, self.spawn_sticker)

    def _draw_sticker(self, canvas: tk.Canvas, width: int, height: int, base_color: str, accent: str):
        shadow_color = darken(base_color, 0.4)
        canvas.create_rectangle(
            18, 24, width - 12, height - 4,
            fill=shadow_color, outline=shadow_color
        )
        canvas.create_rectangle(
            10, 10, width - 20, height - 20,
            outline=base_color, fill=base_color, width=0
        )
        canvas.create_rectangle(
            10, 10, width - 20, height - 20,
            outline=lighten(base_color, 0.15), width=2
        )

        light_color = lighten(base_color, 0.2)
        canvas.create_oval(20, 20, 60, 60, fill=light_color, outline=light_color)
        canvas.create_oval(width - 80, height - 60, width - 40, height - 20, fill=light_color, outline=light_color)

        canvas.create_text(
            width / 2, height / 2 - 15,
            text=random.choice(MAIN_MESSAGES),
            font=("Microsoft YaHei", 16, "bold"),
            fill=darken(accent, 0.3),
            width=width - 80,
            justify="center"
        )

        canvas.create_text(
            width / 2, height - 45,
            text=random.choice(SUB_MESSAGES),
            font=("Microsoft YaHei", 12),
            fill=darken(accent, 0.1)
        )

        for _ in range(5):
            size = random.randint(12, 18)
            canvas.create_text(
                random.randint(30, width - 40),
                random.randint(30, height - 40),
                text=random.choice(["✦", "♡", "✨"]),
                fill=accent,
                font=("Segoe UI Symbol", size)
            )

    def _fade_in(self, window: tk.Toplevel, step: int = 0):
        if not window.winfo_exists() or not self.running:
            return
        alpha = min(1.0, step / 10)
        window.attributes("-alpha", alpha)
        if alpha < 1.0:
            window.after(35, self._fade_in, window, step + 1)

    def _fade_out_and_destroy(self, window: tk.Toplevel, step: int = 10):
        if not window.winfo_exists():
            return
        alpha = max(0.0, step / 10)
        window.attributes("-alpha", alpha)
        if alpha <= 0:
            try:
                window.destroy()
            finally:
                self.sticker_configs = [cfg for cfg in self.sticker_configs if cfg["window"] != window]
        else:
            window.after(35, self._fade_out_and_destroy, window, step - 1)

    def animate(self):
        if not self.running:
            return
        now = time.time()
        alive_configs = []
        for cfg in self.sticker_configs:
            window = cfg["window"]
            if not window.winfo_exists():
                continue
            offset = math.sin(now * cfg["speed"] + cfg["phase"]) * cfg["amplitude"]
            new_y = int(cfg["y"] + offset)
            window.geometry(f"{cfg['width']}x{cfg['height']}+{cfg['x']}+{new_y}")
            alive_configs.append(cfg)
        self.sticker_configs = alive_configs
        if self.running:
            self.root.after(30, self.animate)

    def show_confirm_frame(self):
        """显示简洁的确认框架（居中、干净）"""
        self.confirm_shown = True
        # 不再停止贴纸动画，让现有贴纸继续浮动
        # self.running = False  # 停止贴纸动画和生成

        # 确认框尺寸（更大更醒目）
        frame_width = 480
        frame_height = 280

        # 居中位置
        pos_x = (self.screen_w - frame_width) // 2
        pos_y = (self.screen_h - frame_height) // 2

        # 创建确认框窗口（置顶）
        confirm_frame = tk.Toplevel(self.root)
        confirm_frame.attributes("-topmost", True)
        confirm_frame.overrideredirect(True)  # 隐藏标题栏，保持简洁
        confirm_frame.attributes("-alpha", 0.0)
        confirm_frame.configure(bg=BG_COLOR)
        confirm_frame.geometry(f"{frame_width}x{frame_height}+{pos_x}+{pos_y}")

        # 简洁白色框架（突出文字，不花哨）
        canvas = tk.Canvas(
            confirm_frame,
            width=frame_width,
            height=frame_height,
            bg=BG_COLOR,
            highlightthickness=0
        )
        canvas.pack(fill="both", expand=True)

        # 白色背景板（圆角效果）
        canvas.create_rectangle(
            10, 10, frame_width - 10, frame_height - 10,
            fill="white",
            outline=lighten("#ff6fa5", 0.2),
            width=2
        )

        # 核心文字（居中，更大更醒目）
        canvas.create_text(
            frame_width / 2,
            frame_height / 2 - 40,
            text="好好生活",
            font=("Microsoft YaHei", 36, "bold"),
            fill="#ff6fa5",
            justify="center"
        )

        # 确认按钮（简洁风格）
        def confirm_quit():
            """点击确认，彻底关闭程序"""
            # 停止音乐
            if pygame and pygame.mixer.get_init():
                pygame.mixer.music.stop()
                pygame.mixer.quit()
            # 停止动画和生成新贴纸
            self.running = False
            # 关闭所有贴纸
            for cfg in self.sticker_configs:
                try:
                    if cfg["window"].winfo_exists():
                        cfg["window"].destroy()
                except:
                    pass
            # 关闭确认框
            confirm_frame.destroy()
            # 终止主程序
            self.root.quit()
            self.root.destroy()

        confirm_btn = tk.Button(
            confirm_frame,
            text="确认",
            font=("Microsoft YaHei", 16, "bold"),
            bg="#ff6fa5",
            fg="white",
            borderwidth=0,
            relief="flat",
            command=confirm_quit,
            activebackground=darken("#ff6fa5", 0.2),
            activeforeground="white"
        )
        confirm_btn.place(x=190, y=160, width=100, height=40)

        # 确认框淡入
        self._fade_in(confirm_frame)

    def run(self):
        self.root.mainloop()


def play_external_music(path: str):
    if not path:
        return
    if pygame is None:
        print("未安装 pygame，无法播放 MP3。请先运行 `pip install pygame`。")
        return
    if not os.path.isfile(path):
        print(f"未找到音乐文件：{path}")
        return

    pygame.mixer.init()
    pygame.mixer.music.load(path)
    pygame.mixer.music.play(-1)
    # 监听确认框状态，方便退出
    while pygame.mixer.music.get_busy():
        time.sleep(0.5)
        if 'app' in locals() and (not app.running or app.confirm_shown):
            pygame.mixer.music.stop()
            break


if __name__ == "__main__":
    app = WarmStickerApp()
    if MUSIC_PATH:
        threading.Thread(target=play_external_music, args=(MUSIC_PATH,), daemon=True).start()
    app.run()