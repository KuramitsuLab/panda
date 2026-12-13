"""学生が書いた AI 関数の間違いを、わかりやすい日本語で伝える。"""
import inspect
import linecache
import os
import traceback

from .othello import can_place_x_y

AXES = 'column は左から数えた「列」、row は上から数えた「行」です（どちらも 0 から）。\n' \
       'return column, row の順（列が先）に返します。board[row][column] とは順番が逆なので注意！'

_HINTS = {
    'IndexError': 'リストの番号が範囲の外です。board[row][column] の row, column が 0〜(盤面の大きさ-1) か、'
                  '空のリストの [0] を取り出していないか確認しましょう。',
    'NameError': '変数や関数の名前が間違っているか、定義されていません。つづりを確認しましょう。',
    'TypeError': '値の種類（数・リスト・None など）が合っていない演算をしています。',
    'ValueError': '値は正しい種類ですが、中身が不適切です。置ける場所がないのに探していませんか？',
    'KeyError': '辞書にないキーを使っています。',
    'AttributeError': 'そのオブジェクトにはない機能を使っています。つづりを確認しましょう。',
    'ZeroDivisionError': '0 で割っています。',
    'SyntaxError': '書き方（文法）が間違っています。',
    'RecursionError': '関数が自分自身を呼び続けています。',
    'UnboundLocalError': '代入する前の変数を使っています。',
}


class MoveError(Exception):
    """AI が返した手が不正だった。reason: 何が悪いか / hint: どう直すか。"""

    def __init__(self, reason, hint=''):
        super().__init__(reason)
        self.reason = reason
        self.hint = hint


def validate_ai(fn, who):
    """play()/run() に渡された AI が place(board, stone) 関数として使えるか確認する。"""
    if fn is None:
        return
    if not callable(fn):
        raise TypeError(
            f'{who}に渡されたものは関数ではありません: {fn!r}\n'
            '→ 関数名だけを渡します。 play(my_ai) のように、( ) を付けずに書きましょう。\n'
            '  my_ai(board, stone) のように呼び出した結果ではありません。')
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return
    try:
        sig.bind([], 1)
    except TypeError:
        raise TypeError(
            f'{who}の関数 {getattr(fn, "__name__", fn)}{sig} は、引数を 2 つ受け取る必要があります。\n'
            '→ def my_ai(board, stone): のように、盤面 board と自分の石 stone を受け取ります。') from None


def _as_int(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    try:
        import operator
        return operator.index(v)  # numpy の整数など
    except TypeError:
        return None


def check_move(board, stone, ret):
    """place の戻り値 ret を検査し、正しければ (column, row) を返す。ダメなら MoveError。"""
    n = len(board)
    if ret is None:
        raise MoveError('place が何も返しませんでした (None)。',
                        'return column, row と書き忘れていませんか？ if の中だけで return していると、'
                        '条件に合わないとき None になります。')
    if not isinstance(ret, (tuple, list)):
        raise MoveError(f'(column, row) の 2 つの値を返してください。返された値: {ret!r}',
                        'return column, row のように、2 つの数をカンマで区切って返します。\n' + AXES)
    if len(ret) != 2:
        raise MoveError(f'返す値は (column, row) の 2 つです。{len(ret)} 個返されました: {ret!r}', AXES)
    column, row = _as_int(ret[0]), _as_int(ret[1])
    if column is None or row is None:
        bad = ret[0] if column is None else ret[1]
        hint = '列と行は整数 (int) で返します。'
        if isinstance(bad, float):
            hint += ' 割り算 / は小数になります。整数にするには // か int(...) を使いましょう。'
        elif isinstance(bad, str):
            hint += ' 文字列は int("3") のように整数に変換しましょう。'
        raise MoveError(f'列と行は整数にしてください。返された値: {ret!r}', hint)

    pos = f'(column={column}, row={row})'
    swapped = (0 <= row < n and 0 <= column < n and can_place_x_y(board, stone, row, column))
    swap_hint = (f'column と row を逆に返していませんか？ (column, row) = ({row}, {column}) なら置けます。\n'
                 + AXES) if swapped else AXES
    if not (0 <= column < n and 0 <= row < n):
        raise MoveError(f'{pos} は盤面の外です。column, row は 0 から {n - 1} までです。', swap_hint)
    if board[row][column] != 0:
        raise MoveError(f'{pos} にはすでに石があります。', swap_hint)
    if not can_place_x_y(board, stone, column, row):
        raise MoveError(f'{pos} に置いても、相手の石を挟めません。', swap_hint)
    return column, row


def _user_frame(tb):
    """トレースバックから、panda ライブラリの外（学生のコード）の最後のフレームを取る。"""
    here = os.path.dirname(os.path.abspath(__file__))
    found = None
    for fs in traceback.extract_tb(tb):
        try:
            inside = os.path.abspath(fs.filename).startswith(here)
        except Exception:
            inside = False
        if not inside:
            found = fs
    return found


def describe_exception(e):
    """AI 関数で起きた例外を (reason, hint) にする。"""
    kind = type(e).__name__
    reason = f'AI の関数の中でエラーが起きました: {kind}: {e}'
    fs = _user_frame(e.__traceback__)
    where = ''
    if fs is not None:
        line = fs.line or linecache.getline(fs.filename, fs.lineno).strip()
        where = f'{fs.lineno} 行目 ({fs.name})' + (f': {line}' if line else '')
    hint = _HINTS.get(kind, '')
    if isinstance(e, ValueError) and 'ありません' in str(e):
        hint = '置ける場所が見つからないときに、そのまま座標を返そうとしていませんか？'
    return reason, '\n'.join(part for part in (('場所: ' + where) if where else '', hint) if part)
