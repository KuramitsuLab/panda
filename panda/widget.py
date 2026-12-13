"""JS 製の盤面ウィジェットを Notebook (Colab) に表示する。"""
import json
import os
import itertools

try:  # Google Colab 以外では None
    from google.colab import output as google_output
except ImportError:
    google_output = None

from IPython.display import HTML, JSON, display

_STATIC = os.path.join(os.path.dirname(__file__), 'static')
_ids = itertools.count()
_asset_cache = {}


def _asset(name):
    if name not in _asset_cache:
        with open(os.path.join(_STATIC, name), encoding='utf-8') as f:
            _asset_cache[name] = f.read()
    return _asset_cache[name]


def _safe_json(obj):
    return json.dumps(obj, ensure_ascii=False).replace('</', '<\\/')


def show(game, replay=None, width=360):
    """game の盤面を表示する。

    replay=None なら対話モード（クリックで Python の AI と対戦）。
    replay=イベント列 なら再生モード（AI 同士の対局を再生）。
    """
    uid = next(_ids)
    callback = f'panda.othello{uid}'
    if replay is None:
        if google_output is None:
            print('⚠️ Google Colab 上で実行してください（対戦には Colab の機能を使います）')
        else:
            def handler(cmd='start', column=None, row=None):
                try:
                    return JSON(game.handle(cmd, column, row))
                except Exception:
                    import traceback
                    traceback.print_exc()
                    return JSON({'events': [], 'state': game.state(), 'init': None})
            google_output.register_callback(callback, handler)
    config = {
        'id': f'panda{uid}',
        'callback': callback,
        'width': width,
        'size': game.size,
        'board': game.init_board,
        'faces': {'1': game.face(1), '2': game.face(2)},
        'replay': replay,
        'state': game.state() if replay is None else None,
    }
    html = (f'<div id="panda{uid}" class="panda-root"></div>'
            f'<style>{_asset("othello.css")}</style>'
            f'<script>{_asset("othello.js")}\n'
            f'PandaOthello({_safe_json(config)});</script>')
    display(HTML(html))
