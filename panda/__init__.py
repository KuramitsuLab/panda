"""Panda Othello: Google Colab で遊べる・AI を作れるオセロ。"""
import time as _time

from .othello import (BLACK, WHITE, EMPTY, PandaAI, make_board, copy,
                      can_place_x_y, can_place, legal_moves, random_place,
                      move_stone, count_stone)
from .game import Game

__version__ = '0.1.0'


def play(ai=None, board=None, human=BLACK):
    """人間 (黒=先手) が AI と対戦する。

    ai: AI オブジェクト (省略するとランダムに置くパンダ)
    board: 6 / 8 などの大きさ、または盤面そのもの
    human: BLACK なら先手、WHITE なら後手で遊ぶ
    """
    from .widget import show
    ai = ai or PandaAI()
    players = {BLACK: None, WHITE: ai} if human == BLACK else {BLACK: ai, WHITE: None}
    game = Game(players[BLACK], players[WHITE], board)
    show(game)


def run(blackai=None, whiteai=None, board=None):
    """AI 同士を対戦させて、結果を再生する。(黒の数, 白の数) を返す。"""
    from .widget import show
    blackai = blackai or PandaAI()
    whiteai = whiteai or PandaAI()
    game = Game(blackai, whiteai, board)
    events = game.play_all()
    show(game, replay=events)
    black, white = game.state()['black'], game.state()['white']
    print(f'先手 黒 {game.face(BLACK)}: {black}  後手 白 {game.face(WHITE)}: {white}')
    print(f'思考時間: 黒 {game.face(BLACK)}: {game.times[BLACK]:.5f}秒, '
          f'白 {game.face(WHITE)}: {game.times[WHITE]:.5f}秒')
    return black, white


play_othello = play
run_othello = run
