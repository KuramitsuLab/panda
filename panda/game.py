"""対局の進行管理。表示には依存せず、JS へ渡す「イベント列」を作る。"""
import time
import traceback

from .check import MoveError, check_move, describe_exception, validate_ai
from .othello import (BLACK, WHITE, make_board, copy, legal_moves,
                      move_stone, count_stone, can_place_x_y, pandaAI)


def label(fn):
    """AI 関数の表示名。pandaAI は 🐼、それ以外は 🤖 + 関数名。"""
    if fn is pandaAI:
        return '🐼'
    name = getattr(fn, '__name__', '')
    return '🤖' if name in ('', '<lambda>') else '🤖 ' + name


NAME = {BLACK: '黒', WHITE: '白'}


class Game(object):
    """黒・白それぞれに AI 関数 place(board, stone) か人間(None)を割り当てて進める。

    イベントは dict:
      move : 石を置いた  {stone, x(列), y(行), flips, black, white, time}
      pass : パス        {stone}
      foul : 反則負け    {stone, x(列), y(行), reason}
      end  : 終局        {black, white, result}  result = black|white|draw
    """

    def __init__(self, black=None, white=None, board=None):
        if board is None:
            board = 6
        self.size_or_board = board
        validate_ai(black, '黒')
        validate_ai(white, '白')
        self.players = {BLACK: black, WHITE: white}
        self.reset()

    def reset(self):
        b = self.size_or_board
        self.board = make_board(b) if isinstance(b, int) else copy(b)
        self.init_board = copy(self.board)
        self.turn = BLACK
        self.over = False
        self.times = {BLACK: 0.0, WHITE: 0.0}

    @property
    def size(self):
        return len(self.board)

    def face(self, stone):
        ai = self.players[stone]
        return '🧑' if ai is None else label(ai)

    def state(self):
        black, white = count_stone(self.board)
        legal = [] if self.over else legal_moves(self.board, self.turn)
        return {
            'board': copy(self.board),
            'turn': self.turn,
            'legal': [list(m) for m in legal],
            'black': black,
            'white': white,
            'over': self.over,
            'human': self.players[self.turn] is None and not self.over,
        }

    def _counts(self):
        black, white = count_stone(self.board)
        return {'black': black, 'white': white}

    def _end(self, events, result=None):
        self.over = True
        c = self._counts()
        if result is None:
            result = 'black' if c['black'] > c['white'] else \
                'white' if c['black'] < c['white'] else 'draw'
        events.append({'type': 'end', 'result': result, **c})

    def _apply(self, events, stone, column, row, elapsed=0.0):
        flips = move_stone(self.board, stone, column, row)
        events.append({'type': 'move', 'stone': stone, 'x': column, 'y': row,
                       'flips': [list(f) for f in flips],
                       'time': elapsed, **self._counts()})
        self.turn = 3 - stone

    def _foul(self, events, stone, column, row, reason, hint):
        who = f'{NAME[stone]} {self.face(stone)}'
        print(f'❌ {who}: {reason}')
        if hint:
            print('\n'.join('   ' + line for line in hint.split('\n')))
        events.append({'type': 'foul', 'stone': stone, 'x': column, 'y': row,
                       'reason': reason, 'hint': hint})
        self._end(events, 'white' if stone == BLACK else 'black')

    def _ai_move(self, events, stone):
        ai = self.players[stone]
        start = time.time()
        try:
            ret = ai(copy(self.board), stone)
        except Exception as e:
            reason, hint = describe_exception(e)
            traceback.print_exc()
            self._foul(events, stone, -1, -1, reason, hint)
            return
        elapsed = time.time() - start
        self.times[stone] += elapsed
        try:
            column, row = check_move(self.board, stone, ret)
        except MoveError as e:
            bc, br = (ret if isinstance(ret, (tuple, list)) and len(ret) == 2
                      and all(isinstance(v, int) for v in ret) else (-1, -1))
            self._foul(events, stone, bc, br, e.reason, e.hint)
            return
        self._apply(events, stone, column, row, elapsed)

    def _advance(self, events):
        """人間の番になるか、終局するまで進める。"""
        while not self.over:
            stone = self.turn
            if not legal_moves(self.board, stone):
                if not legal_moves(self.board, 3 - stone):
                    self._end(events)
                    break
                events.append({'type': 'pass', 'stone': stone})
                self.turn = 3 - stone
                continue
            if self.players[stone] is None:
                break  # 人間の入力待ち
            self._ai_move(events, stone)
        return events

    # --- JS から呼ばれる操作 ---
    def start(self):
        return self._advance([])

    def click(self, column, row):
        events = []
        if self.over or self.players[self.turn] is not None:
            return events
        if not can_place_x_y(self.board, self.turn, column, row):
            return [{'type': 'illegal', 'x': column, 'y': row}]
        self._apply(events, self.turn, column, row)
        return self._advance(events)

    def play_all(self):
        """全員 AI の対局を最後まで進める。"""
        return self._advance([])

    def handle(self, cmd, column=None, row=None):
        """JS からのコマンドを処理して JSON 化できる dict を返す。"""
        if cmd == 'reset':
            self.reset()
            events = self.start()
        elif cmd == 'click':
            events = self.click(int(column), int(row))
        else:
            events = self.start()
        return {'events': events, 'state': self.state(),
                'init': self.init_board if cmd == 'reset' else None}
