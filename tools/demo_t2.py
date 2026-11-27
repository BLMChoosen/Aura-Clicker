"""Record a captioned demonstration using the real T2 screens and input flow."""
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from aura_clicker.app import Game
from aura_clicker.config import settings as cfg
from aura_clicker.utils import load_font

FPS = 24
STEP = 1 / FPS


class Recorder:
    def __init__(self, video, game):
        self.video = video
        self.game = game
        self.canvas = pygame.Surface((1240, 720))
        self.caption_font = load_font(20)
        self.pointer = pygame.Vector2(0, 0)
        self.flash = 0
        self.has_pointer = False

    def click(self, pos):
        self.pointer.update(pos)
        self.has_pointer = True
        self.flash = 6
        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
        self.game.handle_events()

    def menu(self, action):
        self.click(next(rect.center for key, _, rect in self.game.main_menu.buttons if key == action))

    def frames(self, seconds, caption):
        for _ in range(round(seconds * FPS)):
            self.game.update(STEP)
            self.game.draw()
            self.canvas.blit(self.game.screen, (0, 0))
            if self.has_pointer:
                pygame.draw.circle(self.canvas, cfg.OUTLINE_COLOR, self.pointer, 10, 3)
                pygame.draw.circle(self.canvas, cfg.HUD_COLOR, self.pointer, 10, 1)
            if self.flash > 0:
                radius = 28 - 2 * self.flash
                pygame.draw.circle(self.canvas, cfg.ACCENT_YELLOW, self.pointer, radius, 3)
                self.flash -= 1
            pygame.draw.rect(self.canvas, cfg.PANEL_BG_DARK, (0, 640, 1240, 80))
            pygame.draw.line(self.canvas, cfg.PANEL_BORDER, (0, 640), (1240, 640), 2)
            label = self.caption_font.render(caption, True, cfg.HUD_COLOR)
            self.canvas.blit(label, label.get_rect(center=(620, 680)))
            self.video.stdin.write(pygame.image.tobytes(self.canvas, "RGB"))


def demo(recorder):
    game = recorder.game
    view = game.challenge_screen
    recorder.frames(2, "Aura Clicker · Desafio T2 | Demonstração com entradas automatizadas")
    recorder.menu("difficulty")
    recorder.frames(2, "1. Abra Dificuldade e escolha um dos três presets.")
    for choice in (2, 0):
        recorder.click(view.choices[choice].center)
        recorder.frames(1, "Cada dificuldade muda as metas, o tempo, a velocidade e os obstáculos.")
    for letter in "Jogador T2":
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text=letter))
        game.handle_events()
        recorder.frames(0.1, "2. Digite seu nome e inicie o desafio.")
    recorder.frames(1, "2. Digite seu nome e inicie o desafio.")
    recorder.click(view.start.center)
    recorder.frames(1.7, "Fase 1 · Gere 120 aura. Clique no 6-7 ou pressione espaço.")
    bought = set()
    while game.challenge.phase == "farm":
        run = game.challenge
        for i, row in enumerate(view.rows):
            if i not in bought and run.economy.aura >= run.generators.cost(i):
                recorder.click(row.center)
                bought.add(i)
                recorder.frames(0.75, "Compre brainrots para produzir aura automaticamente.")
        recorder.click(tuple(view.button.center))
        recorder.frames(0.125, "A meta conta toda a aura produzida, inclusive a que você gastou.")
        assert game.challenge.phase != "lost"
    assert game.challenge.phase == "briefing"
    recorder.frames(3, "3. A primeira meta foi atingida. Clique em Entrar em Ohio.")
    recorder.click(view.proceed.center)
    recorder.frames(1.8, "Fase 2 · Acerte Abacatudo no círculo verde antes do fim do tempo.")
    recorder.click(game.challenge.obstacles[0].rect.center)
    recorder.frames(1, "Os losangos vermelhos são obstáculos. Cada erro desconta 2 segundos.")
    while game.challenge.phase == "ohio":
        recorder.click(game.challenge.target.rect.center)
        recorder.frames(0.75, "Acerte os alvos com o mouse ou use as setas e espaço.")
    assert game.challenge.phase == "won" and game.record_saved
    recorder.frames(3, "Desafio concluído. O SQLite registrou a pontuação desta partida.")
    recorder.click(view.proceed.center)
    recorder.frames(2.5, "4. Veja o recorde em Ranking. As abas separam as dificuldades.")
    game.quit()
    recorder.game = Game()
    recorder.menu("ranking")
    recorder.click(recorder.game.ranking_menu.tabs[0].center)
    assert recorder.game.ranking_rows[0]["player_name"] == "Jogador T2"
    recorder.frames(3, "O mesmo recorde continua no ranking após reabrir o jogo.")
    recorder.game.quit()


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "dist/Aura Clicker - Demo T2.mp4")
    path.parent.mkdir(parents=True, exist_ok=True)
    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", "1240x720",
            "-framerate", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
            "-preset", "fast", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(path)]
    original_db = cfg.DB_PATH
    with TemporaryDirectory(prefix="aura-t2-demo-") as work:
        cfg.DB_PATH = str(Path(work) / "demo.sqlite")
        try:
            with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
                try:
                    demo(Recorder(video, Game()))
                finally:
                    video.stdin.close()
                if video.wait() != 0:
                    raise RuntimeError("Falha ao codificar o vídeo.")
        finally:
            pygame.quit()
            cfg.DB_PATH = original_db
    print(path.resolve())


if __name__ == "__main__":
    main()
