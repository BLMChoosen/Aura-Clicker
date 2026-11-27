import sqlite3
from contextlib import closing

import pygame
import pytest

from aura_clicker.config import settings as cfg
from aura_clicker.systems import db
from aura_clicker.systems.challenge import DIFFICULTIES, Challenge


@pytest.mark.parametrize("preset", DIFFICULTIES)
def test_two_distinct_phases_and_scoring(preset):
    run = Challenge("João", preset)
    for _ in range(15):
        run.farm_click()
    assert run.buy_generator(0)
    assert run.economy.aura == 0
    assert run.stats.total_aura_earned == 15
    run.update(10)
    while run.phase == "farm":
        run.farm_click()
    assert run.phase == "briefing"
    assert run.start_ohio()
    assert len(run.obstacles) == preset.obstacles
    assert abs(run.target.vx) == pytest.approx(180 * preset.speed)
    start_time = run.remaining
    assert run.hit(run.obstacles[0].rect.center) == "miss"
    assert run.remaining == start_time - 2
    for _ in range(preset.hits):
        assert run.hit(run.target.rect.center) == "hit"
    assert run.phase == "won"
    assert run.score == run.stats.total_aura_earned + preset.hits * 25 + int(run.time_bonus) * 5
    assert run.hit((50, 50)) is None


def test_timeout_cannot_record_a_score():
    run = Challenge("Teste", DIFFICULTIES[2])
    run.update(60)
    assert run.phase == "lost"
    assert run.score is None


def test_t2_farm_uses_requested_brainrots_with_short_run_prices():
    run = Challenge("Teste", DIFFICULTIES[0])
    assert [item.id for item in run.generators.definitions] == [
        "tung_tung_tung_sahur", "tralalero_tralala",
    ]
    assert [run.generators.cost(i) for i in range(2)] == [15, 60]


def test_ranking_filters_and_retries_are_idempotent(tmp_path):
    path = tmp_path / "ranking.sqlite"
    db.record_score(path, "id-a", "João", "easy", 500)
    db.record_score(path, "id-a", "João", "easy", 500)
    db.record_score(path, "id-b", "Ana", "easy", 620)
    db.record_score(path, "id-c", "Eva", "hard", 1010)
    rows = db.list_scores(path, "easy")
    assert [row["player_name"] for row in rows] == ["Ana", "João"]
    assert rows[0]["score"] == 620 and rows[0]["difficulty"] == "easy"
    assert rows[0]["recorded_at"]
    with closing(sqlite3.connect(path)) as connection:
        assert connection.execute("SELECT count(*) FROM ranking").fetchone()[0] == 3


def test_challenge_runs_through_the_menu_and_reopens_ranking(tmp_path, monkeypatch):
    from aura_clicker.app import Game

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setattr(cfg, "DB_PATH", tmp_path / "game.sqlite")
    try:
        game = Game()
        difficulty = next(rect for action, _, rect in game.main_menu.buttons if action == "difficulty")
        game._handle_click(difficulty.center)
        game.draw()
        game._handle_click(game.challenge_screen.choices[0].center)
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text="João"))
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        game.handle_events()
        game.draw()
        assert game.state == "challenge"
        for _ in range(game.challenge.difficulty.aura):
            game._handle_click(game.challenge_screen.button.center)
        assert game.challenge.phase == "briefing"
        game.draw()
        game._handle_click(game.challenge_screen.proceed.center)
        game.update(0.05)
        game.draw()
        while game.challenge.phase == "ohio":
            game._handle_click(game.challenge.target.rect.center)
        game.draw()
        assert game.challenge.phase == "won" and game.record_saved
        game._handle_click(game.challenge_screen.proceed.center)
        game.draw()
        assert game.ranking_rows[0]["player_name"] == "João"
        assert game.ranking_rows[0]["score"] == game.challenge.score
        assert all(slot is None for slot in db.list_slots(cfg.DB_PATH).values())

        reopened = Game()
        reopened._open_ranking("easy")
        assert reopened.ranking_rows == game.ranking_rows
        reopened._handle_click(reopened.ranking_menu.tabs[1].center)
        assert reopened.ranking_rows == []
    finally:
        pygame.quit()


def test_error_log_records_asset_db_and_execution_failures(tmp_path, monkeypatch):
    from aura_clicker import __main__ as launcher
    from aura_clicker.utils.assets import load_image

    monkeypatch.setattr(cfg, "DB_PATH", tmp_path / "game.sqlite")

    class BrokenGame:
        def run(self):
            assert load_image("missing-for-test.png") is None
            with pytest.raises(sqlite3.Error):
                db.list_scores(tmp_path, "easy")
            raise RuntimeError("teste de execução")

    monkeypatch.setattr(launcher, "Game", BrokenGame)
    with pytest.raises(RuntimeError, match="teste de execução"):
        launcher.main()
    log = (tmp_path / "error.log").read_text(encoding="utf-8")
    assert "Falha ao carregar imagem" in log
    assert "Falha de acesso ao SQLite" in log
    assert "Exceção durante a execução" in log


def test_ohio_click_hits_last_visible_position_and_respects_deadline(tmp_path, monkeypatch):
    from aura_clicker.app import Game

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setattr(cfg, "DB_PATH", tmp_path / "game.sqlite")
    try:
        game = Game()
        game.challenge_name = "Ana"
        game.difficulty = DIFFICULTIES[-1]
        game._start_challenge()
        for _ in range(game.difficulty.aura):
            game._challenge_action()
        game._advance_challenge_screen()
        visible_center = game.challenge.target.rect.center
        pygame.event.post(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=visible_center))
        game._frame(0.18)
        assert game.challenge.hits == 1
        game.challenge.remaining = 0.1
        pygame.event.post(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=game.challenge.target.rect.center))
        game._frame(0.2)
        assert game.challenge.phase == "lost" and game.challenge.hits == 1
    finally:
        pygame.quit()
