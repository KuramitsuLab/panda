# panda 🐼 パンダオセロ

**オセロで遊んで、自分でオセロ AI を作って戦わせる** Python の教材ライブラリです。
ブラウザだけで使えます（Google Colab 上で動きます。パソコンへのインストールは不要です）。

- 🎮 盤面をクリックして、コンピュータと対戦できる
- 🧠 AI は Python の**関数**として書く（短いものなら 3 行）
- 🤖 AI 同士を戦わせて、強さを比べられる
- 💬 間違えたときは、**原因と直し方を日本語で**教えてくれる

📖 講義ノート: <https://note.com/kkuramitsu/n/n15682979bfaa>

---

## はじめよう（Google Colab）

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/KuramitsuLab/panda/blob/main/notebooks/panda_othello.ipynb)

上のボタンから**サンプルノートブック**を開くと、下の内容を順番に試せます（Google アカウントが必要です）。
自分で一から始める場合は、次の 3 ステップです。

**① Colab を開く** — <https://colab.research.google.com/> で「ノートブックを新規作成」を選びます。

**② インストールする**（最初に 1 回だけ）— セルに次を書いて、左の ▶ ボタン（または `Shift + Enter`）で実行します。

```python
!pip install git+https://github.com/KuramitsuLab/panda
```

**③ 遊ぶ** — 次のセルを実行すると盤面が出ます。クリックして、あなた（黒）の石を置きましょう。
置ける場所には白い点が出ます。

```python
import panda
panda.play()
```

盤面の大きさは `panda.play(board=8)` で 8×8 にできます。

---

## AI を作ろう

AI は **`place(board, color)` という関数**です。「次はここに置く」という場所を返します。

```python
def my_ai(board, color):
    moves = panda.legal_moves(board, color)   # 置ける場所の一覧
    return moves[0]                           # いちばん最初の場所に置く

panda.play(my_ai)                             # あなた(黒) vs my_ai(白)
```

| 名前 | 意味 |
|---|---|
| `board` | 盤面。2 次元のリストで、`board[row][column]` で調べる（`0`: 空, `1`: 黒, `2`: 白） |
| `color` | 自分の石。黒なら `1`、白なら `2` |
| 返す値 | 置く場所を `return column, row`（列, 行）の形で返す |

### ⚠️ 「列」と「行」の順番に注意！

![盤面の座標：列(column)と行(row)。★のマスは board[1][3] で調べ、return 3, 1 で返す](docs/images/coordinates.svg)

- 左上が `(0, 0)`。列（column）は左から、行（row）は上から数えます。
- `*` の場所を調べるときは `board[1][3]`（**行が先**）、
  返すときは `return 3, 1`（**列が先**）。順番が逆になるので、間違えやすいところです。
- 間違えると、反則負けになり、「`column` と `row` を逆に返していませんか？」のようにヒントが出ます。

### 対戦のしかた

| 書き方 | 対戦 |
|---|---|
| `panda.play()` | あなた(黒) vs パンダ AI |
| `panda.play(f)` | あなた(黒) vs `f` |
| `panda.play(black=f)` | `f`(黒) vs あなた(白) |
| `panda.play(black=f1, white=f2)` | `f1` vs `f2`（人間なし。対戦を再生して見られる） |

`f` には関数の名前だけを書きます（`panda.play(my_ai)`。`my_ai()` と `( )` を付けてはいけません）。

### 最初から入っている AI

| 名前 | 動き |
|---|---|
| `panda.pandaAI` 🐼 | 左上から順に探して、最初に置ける場所に置く。いつも同じ手を打つ |
| `panda.random` | 置ける場所から、ランダムに選ぶ |
| `panda.hyoka` | 評価表を使う（次の節） |

---

## 評価表を使った AI

マスごとに**点数**をつけた表（評価表）を使い、置ける場所のうち**点数がいちばん高いマス**に置く AI です。
角は取られにくいので高得点、角のとなりは相手に角を取られやすいので低得点にするのが定番の考え方です。

```python
panda.play(panda.hyoka)                      # 標準の評価表の AI と対戦

table = panda.eval_table(6)                  # 標準の表を取り出す
table[0][0] = 100                            # 左上の角をもっと高くしてみる
my_hyoka = panda.make_hyoka(table)           # 自分の評価表で AI を作る
panda.play(black=my_hyoka, white=panda.hyoka)
```

![評価表の例。角は30点、角のとなりは-12点、角の斜めとなりは-15点](docs/images/eval-table.svg)

表は `board` と同じ形で、`table[row][column]` がそのマスの点数です。
点数を調整して、`panda.hyoka` に勝てる AI を目指してみましょう。

---

## 使える関数一覧

| 関数 | 説明 |
|---|---|
| `legal_moves(board, color)` | 置ける場所の一覧 `[(column, row), ...]` |
| `can_place_at(board, color, column, row)` | `(column, row)` に置けるか（`True` / `False`） |
| `can_place(board, color)` | どこかに置ける場所があるか |
| `move_stone(board, color, column, row)` | 石を置いて `board` を更新し、ひっくり返した場所の一覧を返す |
| `copy(board)` | 盤面のコピー（「置いたらどうなるか」の先読みに使う） |
| `count_stone(board)` | `(黒の数, 白の数)` |
| `eval_table(size)` | 標準の評価表を作る |
| `make_hyoka(table)` | 評価表から AI 関数を作る |
| `run(black, white)` | AI 同士を対戦させて再生し、`(黒の数, 白の数)` を返す |

ルール:

- 渡される `board` はコピーなので、書き換えても本番の盤面には影響しません。
- 置けない場所を返したり、エラーを起こしたりすると**反則負け**です。原因と直し方のヒントが、盤面の下とセルの出力に出ます。

---

## うまくいかないとき

- **盤面が出ない・クリックしても反応しない** — Google Colab で実行していますか？
  対戦（`panda.play`）は Colab の機能を使うので、パソコンの Jupyter では動きません。
- **「Python と通信できません」と出る** — 時間がたってランタイムが切れたか、保存した出力を開き直した状態です。`panda.play(...)` のセルをもう一度実行します。
- **AI を書き直したのに変わらない** — AI を書いたセルを実行し直してから、`panda.play(...)` のセルも実行し直します。
- **ライブラリが新しくなったのに反映されない** — 次のように入れ直し、メニューの「ランタイム → セッションを再起動」をしてから `import panda` をやり直します。

  ```python
  !pip install --force-reinstall --no-deps git+https://github.com/KuramitsuLab/panda
  ```

---

## 先生方へ（授業で使うとき）

- **準備するもの**: インターネットにつながるブラウザと、生徒の Google アカウントだけです。インストール作業はありません。
- **進め方の例**: ①サンプルノートブックで遊ぶ → ②`legal_moves` で最初の AI を作る（関数・リスト・繰り返しの練習）
  → ③評価表を書き換えて強くする → ④生徒の AI 同士で対戦する。
- **学べる内容**: 関数と戻り値、リストと 2 次元リスト、`for` と `if`、座標の扱い、評価関数の考え方。
- **エラーが親切**: AI の間違い（`None` を返す・列と行の取り違え・範囲外・石がすでにある・Python のエラーなど）は、
  日本語で原因・場所・直し方のヒントが出るので、生徒が自分で直しやすくなっています。
- **注意**: 対戦モードの動作は Google Colab を前提にしています。事前に先生の環境で一度試してから授業に使ってください。
- PyPI には登録していません。GitHub から `pip install` します。

---

## パッケージの構成

```
panda/
├── README.md                  この文書
├── pyproject.toml             パッケージの設定（pip install git+... に必要）
├── docs/images/               README 用の図（SVG）
├── notebooks/
│   └── panda_othello.ipynb    Colab 用サンプルノートブック
├── panda/                     ライブラリ本体
│   ├── __init__.py            生徒が使う入口（play, run, hyoka など）
│   ├── othello.py             オセロのルール、pandaAI、random（画面に依存しない）
│   ├── table.py               評価表の AI（eval_table, make_hyoka, hyoka）
│   ├── check.py               生徒の AI の間違いを見つけて、日本語で説明する
│   ├── game.py                対局の進行（手番・パス・終局・反則負け）
│   ├── widget.py              盤面を Colab に表示し、クリックを Python に渡す
│   └── static/
│       ├── othello.js         盤面の描画・アニメーション・クリック（JavaScript）
│       └── othello.css        盤面まわりの見た目
└── tests/
    └── test_panda.py          自動テスト
```

![panda のしくみ。ブラウザ(JavaScript)・Python の対局進行・あなたの AI 関数の関係](docs/images/architecture.svg)

しくみ: 盤面の見た目（JavaScript）と、ゲームの中身（Python）を分けています。
Python が「石を置いた」「パスした」などの**イベント**を作り、JavaScript がそれを受け取ってアニメーションで表示します。
盤面をクリックすると、その場所が `google.colab.output.register_callback` を通じて Python に届き、AI の手を計算して返します。

開発者向け: テストは次のコマンドで実行します。

```
python -m unittest discover -s tests -t .
```

---

## ライセンス

MIT
