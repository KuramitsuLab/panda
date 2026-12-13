# panda 🐼

パンダオセロ — Google Colab 上でオセロを遊べて、自分でオセロ AI を作って戦わせられる教材ライブラリです。
盤面の表示・アニメーション・クリック操作は JavaScript で動き、AI は Python で書きます。

📖 講義ノート: <https://note.com/kkuramitsu/n/n15682979bfaa>

## Colab での使い方

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/KuramitsuLab/panda/blob/main/notebooks/panda_othello.ipynb)

サンプルノートブック [`notebooks/panda_othello.ipynb`](notebooks/panda_othello.ipynb) を上のボタンから開くと、インストールから AI 作りまでを順に試せます。
自分で一から始める場合は、次の手順です。

1. [Google Colab](https://colab.research.google.com/) を開き、「ノートブックを新規作成」を選びます（Google アカウントが必要です）。
2. 最初のセルに次の 1 行を書き、セルの左の ▶ ボタン（または `Shift + Enter`）で実行します。
   PyPI には登録していないので、GitHub から直接インストールします。

   ```python
   !pip install git+https://github.com/KuramitsuLab/panda
   ```

3. 次のセルで、オセロを表示します。盤面が出たら、クリックして遊びます。

   ```python
   import panda
   panda.play()
   ```

4. 自分の AI を作るときは、新しいセルに関数を書いて、`play` に渡します。

   ```python
   def my_ai(board, stone):
       return panda.legal_moves(board, stone)[0]

   panda.play(my_ai)                               # 人間 vs my_ai
   panda.play(black=my_ai, white=panda.hyoka)      # AI 同士の対戦
   ```

   AI を書き直したら、そのセルをもう一度実行してから `panda.play(...)` を実行し直します。

### うまくいかないとき

- **盤面が出ない・クリックしても反応しない**: Colab 上で実行していますか？ 対戦 (`panda.play`) は Colab の機能を使うため、
  ローカルの Jupyter では動きません（AI 同士の `panda.run` は動きます）。
- **「Python と通信できません」と出る**: ランタイムが切れたか、保存済みの出力を開き直した状態です。`panda.play(...)` のセルをもう一度実行してください。
- **ライブラリを更新したのに反映されない**: 次のように入れ直し、メニューの「ランタイム → セッションを再起動」を実行してから、`import panda` をやり直します。

  ```python
  !pip install --force-reinstall --no-deps git+https://github.com/KuramitsuLab/panda
  ```

- **反則負けになる**: 画面とセルの出力に、原因と直し方のヒントが出ます。
  列と行の順番（`return column, row`）の間違いが多いので注意しましょう。

## 遊ぶ

```python
import panda
panda.play()          # 人間(黒) vs パンダ(pandaAI)。6x6
panda.play(board=8)   # 8x8
```

盤面をクリックして石を置きます（置ける場所には白い点が出ます）。

## AI を作る

AI は `place(board, stone)` という**関数**です。置く場所 `(column, row)`（列, 行）を返します。左上が `(0, 0)` で、列は左から、行は上から数えます。

```python
import panda

def leftmost(board, stone):
    # 置ける場所のうち、いちばん左上を選ぶ
    return panda.legal_moves(board, stone)[0]

panda.play(leftmost)                              # 人間(黒) vs leftmost
panda.play(black=leftmost, white=panda.pandaAI)  # 関数 vs 関数 の対戦を再生
panda.play(black=leftmost)                        # leftmost(黒) vs 人間(白)
panda.run(leftmost, panda.pandaAI)           # 対戦を再生して (黒の数, 白の数) を返す
```

| 呼び方 | 対戦 |
|---|---|
| `play()` | 人間(黒) vs `pandaAI` |
| `play(f)` / `play(white=f)` | 人間(黒) vs `f` |
| `play(black=f)` | `f`(黒) vs 人間(白) |
| `play(black=f1, white=f2)` | `f1` 対 `f2`（人間なし。結果を再生） |

- `board` は `board[row][column]` の 2 次元リスト（行が先）。**返す順番は `column, row`（列が先）で、`board[...]` とは逆**です。`0`: 空, `1`: 黒 (`panda.BLACK`), `2`: 白 (`panda.WHITE`)
- `stone` は自分の石 (`1` または `2`)
- `place` に渡される盤面はコピーなので、書き換えても本番の盤面には影響しません
- 置けない場所を返す・エラーを起こすと反則負けになります
- 画面には 🤖 と関数名が表示されます（`pandaAI` は 🐼）

## 評価表を使った AI

マスごとに点数をつけた「評価表」を使い、置ける場所のうち点数が一番高いマスに置く AI です。
角は高得点、角のとなりは低得点にするのが定番の考え方です。

```python
panda.play(panda.hyoka)                 # 標準の評価表 (盤面の大きさに合わせて自動)
panda.play(black=panda.hyoka, white=panda.pandaAI)

table = panda.eval_table(6)             # 標準の表を取り出す。table[row][column] が点数
table[0][0] = 100                       # 自分好みに書き換える
panda.play(panda.make_hyoka(table))     # 自分の評価表で AI を作る
```

- `hyoka(board, stone)` … 標準の評価表を使う AI（同点なら左上が優先）
- `make_hyoka(table)` … 評価表 `table` を使う AI 関数を作る
- `eval_table(size)` … 標準の評価表を作る。表は `board` と同じ `table[row][column]` の形

### 使える関数

| 関数 | 説明 |
|---|---|
| `hyoka(board, stone)` | 評価表を使う AI |
| `pandaAI(board, stone)` | パンダ AI。左上から探して最初に置ける場所に置く（いつも同じ手） |
| `legal_moves(board, stone)` | 置ける場所 `[(column, row), ...]` |
| `can_place_at(board, stone, column, row)` | `(column, row)` に置けるか |
| `can_place(board, stone)` | どこかに置けるか |
| `random(board, stone)` | 置ける場所からランダムに 1 つ |
| `move_stone(board, stone, column, row)` | 石を置いて board を更新。ひっくり返した座標のリストを返す |
| `copy(board)` | 盤面のコピー（先読み用） |
| `count_stone(board)` | `(黒の数, 白の数)` |

## 構成

```
panda/
  othello.py      ルール（表示に依存しない純 Python）
  game.py         対局進行。JS に渡すイベント列(move/pass/foul/end)を作る
  widget.py       JS ウィジェットの表示と Colab コールバックの登録
  static/         othello.js / othello.css（盤面の描画・アニメーション・クリック）
tests/            python -m unittest discover -s tests -t .
```

対戦モードでは JS からのクリックを `google.colab.output.register_callback` 経由で
Python に渡し、返ってきたイベント列を JS がアニメーション再生します。
そのため **対戦 (`play`) は Colab 上で動作**します。

## ライセンス

MIT
