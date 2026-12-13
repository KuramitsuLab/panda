"""Panda Othello: Google Colab で遊べる・AI を作れるオセロ。

AI は ``place(board, color)`` という関数で、置く場所 ``(column, row)`` = (列, 行) を返す。
"""
from .othello import (BLACK, WHITE, EMPTY, make_board, copy, can_place_at,
                      can_place, legal_moves, random, move_stone,
                      count_stone, pandaAI)
from .game import Game
from .table import eval_table, make_hyoka, hyoka

__version__ = '0.2.0'


def play(ai=None, board=None, *, black=None, white=None):
    """オセロを表示する。AI は place(board, color) 関数。

    play()                      人間(黒) vs パンダ(pandaAI)
    play(my_ai)                 人間(黒) vs my_ai
    play(black=f1, white=f2)    f1 対 f2 の対戦を再生 (AI 同士)
    play(white=f)               人間(黒) vs f
    play(black=f)               f(黒) vs 人間(白)

    board: 6 / 8 などの大きさ、または盤面そのもの (省略すると 6)
    """
    from .widget import show
    if ai is not None:
        if black is not None or white is not None:
            raise ValueError('ai と black/white は同時に指定できません')
        white = ai
    if black is None and white is None:
        white = pandaAI
    game = Game(black, white, board)
    if black is not None and white is not None:
        show(game, replay=game.play_all())
        _report(game)
    else:
        show(game)


def _report(game):
    b, w = count_stone(game.board)
    print(f'先手 黒 {game.face(BLACK)}: {b}  後手 白 {game.face(WHITE)}: {w}')
    print(f'思考時間: 黒 {game.times[BLACK]:.5f}秒, 白 {game.times[WHITE]:.5f}秒')
    return b, w


def run(black=None, white=None, board=None):
    """AI 同士を対戦させて再生し、(黒の数, 白の数) を返す。省略は pandaAI。"""
    from .widget import show
    game = Game(black or pandaAI, white or pandaAI, board)
    show(game, replay=game.play_all())
    return _report(game)


play_othello = play
run_othello = run
