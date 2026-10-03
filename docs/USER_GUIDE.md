# Breakout Forge ユーザーガイド

Breakout Forge には、二つの使い方があります。

- **プレイヤー**: 用意されたブロック崩しを起動して遊びます。
- **ゲーム制作者**: ステージや画像、ゲーム設定を組み合わせ、自分のブロック崩しを作ります。

ゲームを起動するとステージ選択画面が表示されます。制作者は GUI またはフォルダ内の JSON ファイルでステージを作り、ステージ番号を設定できます。`--stage` を指定して起動した場合は選択画面を省略します。

## プレイヤー向け

### 起動する

1. Windows 配布 ZIP `BreakoutForge-v1.0.0-windows-x64.zip` を展開します。
2. 展開してできた `BreakoutForge` フォルダを開きます。
3. `BreakoutForge.exe` を起動します。

Python などの追加インストールは不要です。`BreakoutForge.exe` と同じ場所にある `config`、`stages`、`assets` などのフォルダは、実行に必要なので移動・削除しないでください。

### 遊ぶステージを選ぶ

ステージを指定せずに起動するとタイトル兼ステージ選択画面が表示されます。↑↓または W/S で選び、Enter または Space、または**「スタート」**で開始します。選択中のステージ名、種類、分割数が表示されます。Esc、Q、**「終了」**またはウィンドウを閉じると終了します。表示順は JSON の `stage_number` の昇順です。

コマンドから直接起動する場合は、`BreakoutForge.exe` のあるフォルダで次のように実行します。

```bat
BreakoutForge.exe --stage sample
```

同梱ステージ名は `standard_sample`、`sample`、`remove_background_sample`、`layered_sample` です。実行例:

```bat
BreakoutForge.exe --stage layered_sample
```

### ゲームを操作する

| 操作 | キー |
|---|---|
| パドルを左へ動かす | ← または A |
| パドルを右へ動かす | → または D |
| ゲームを開始する | Space または Enter |
| クリア後・ゲームオーバー後にやり直す | R |
| ゲームを終了する | ウィンドウを閉じる |

画面上部または下部の HUD にステージ名、状態、スコアが表示されます。READY 中は開始方法とパドル操作も案内します。クリアまたはゲームオーバー後に R キーを押すと、同じステージを最初からやり直します。

### 自分用に表示やゲーム速度を変える

ゲームを終了してから `userdata/settings.json` を編集します。配布版では `BreakoutForge.exe` と同じ場所にある `userdata` フォルダ内、ソース版ではプロジェクトフォルダ内にあります。`settings.json` がなければ作成してください。配布物の `config/user.example.json` をコピーして使うこともできます。

例: ウィンドウサイズとボール速度を変える

```json
{
  "format_version": 1,
  "settings": {
    "display": {
      "width": 1280,
      "height": 720
    },
    "gameplay": {
      "ball_speed": 260
    }
  }
}
```

変更は次回起動時に反映されます。JSON の詳しい設定項目は「ゲーム制作者向け」の設定一覧を参照してください。

## GUI でステージを作る

ゲーム制作者は、別アプリの **Breakout Forge Stage Editor** でステージを作成できます。ゲーム本体のビルドには含まれません。別の Windows 実行ファイルとして配布・起動します。開発者向けの別ビルド手順は [`tools/stage_editor/README.md`](../tools/stage_editor/README.md) を参照してください。

エディターでは列数・行数、ブロック耐久値、得点、ボール速度を入力できます。「画像を追加…」から画像を読み込むと、自動で画像ステージに切り替わります。画像レイヤーは上下順と耐久値を指定できます。右側のプレビューを確認し、「別名で保存…」でゲームの `stages` フォルダを選ぶと、ステージ JSON と画像が保存されます。既存ステージは「ステージフォルダを開く…」から `stage.json` を含むフォルダを選択します。「何ステージ目」に正の整数を設定して保存すると、ゲーム内選択画面でその順に表示されます。保存後に「保存してゲームで試す」を押すと、そのステージで Breakout Forge を起動します。

## ゲーム制作者向け

GUIツールまたは JSON ファイルを使ってステージを作成できます。以下では JSON を直接編集する方法を説明します。Windows 配布版では、次のフォルダが `BreakoutForge.exe` と同じ場所にあります。

```text
BreakoutForge/
├─ BreakoutForge.exe
├─ config/          共通の既定設定
├─ stages/          ステージ定義と画像
├─ userdata/        プレイヤー全体の設定
└─ mods/            Python MOD（上級者向け）
```

### 1. 標準ブロックのステージを作る

`stages` の中に新しいフォルダを作り、その中に `stage.json` を作成します。フォルダ名をここでは `my_stage` とします。

```text
stages/
└─ my_stage/
   └─ stage.json
```

`stage.json` に次の内容を保存します。

```json
{
  "format_version": 1,
  "id": "my_stage",
  "name": "My Stage",
  "stage_number": 5,
  "settings": {
    "stage_size": {
      "columns": 12,
      "rows": 8
    },
    "gameplay": {
      "ball_speed": 320
    },
    "standard_stage": {
      "block_hp": 2,
      "score_per_layer": 150
    }
  }
}
```

この例では、12列×8行のブロックを作ります。ブロックは2回当てると壊れ、ボール速度と破壊時の得点もこのステージ専用の値になります。`settings` に書かなかった項目は共通設定から引き継ぎます。

### 2. 作ったステージを起動する

`Breakout.exe` のあるフォルダで次を実行します。

```bat
BreakoutForge.exe --stage my_stage
```

ステージ名の代わりに `stage.json` のパスを直接指定することもできます。

```bat
BreakoutForge.exe --stage stages\my_stage\stage.json
```

### 作ったゲームを他の人に渡す

作ったステージのフォルダを ZIP にして渡します。たとえば `my_stage` を作った場合、`stages/my_stage/` の中の `stage.json` と、そのステージが使う画像をまとめます。受け取った人は、自分の Breakout Forge フォルダの `stages` に `my_stage` フォルダを置き、次のコマンドで起動します。

```bat
BreakoutForge.exe --stage my_stage
```

相手にも Breakout Forge の Windows 配布版が必要です。ステージで使う画像は必ず一緒に渡してください。
### 3. 画像ステージを作る

ステージフォルダに PNG、JPEG、または WebP 画像を置きます。例では `main.png` を使います。

```text
stages/
└─ my_image_stage/
   ├─ stage.json
   └─ main.png
```

`stage.json` の例:

```json
{
  "format_version": 1,
  "id": "my_image_stage",
  "name": "My Image Stage",
  "stage_number": 6,
  "settings": {
    "break_image": {
      "split": {
        "columns": 20,
        "rows": 12
      },
      "load_mode": "remove_background"
    }
  },
  "layers": [
    {
      "id": "main",
      "image": "main.png",
      "hp": 1
    }
  ]
}
```

画像は指定した列数と行数に論理分割され、それぞれの区画をボールで壊せます。`keep_background` は画像全体をブロックとして扱い、`remove_background` は画像の四隅につながる背景色を透明にします。背景除去の色差は `background_tolerance`（0〜255）で調整できます。

画像を重ねる場合は `layers` に下の画像から順に追加します。上のレイヤーを壊すと、その下の画像が現れます。各レイヤーでは `hp`（耐久値）、`collidable`（衝突するか）、`destructible`（壊せるか）、`visible`（表示するか）を指定できます。

### 4. 設定を調整する

設定は次の順に重ねられ、後の設定が同じ項目を上書きします。

1. `config/common.json`: ゲーム全体の既定値
2. `userdata/settings.json`: プレイヤー全体に適用する設定
3. 選択したステージの `stages/<ステージ名>/stage.json` 内の `settings`: そのステージ固有の設定

ステージごとに変えたい値は `stage.json` の `settings` に、すべてのステージに共通させたい値は `config/common.json` または `userdata/settings.json` に書きます。プレイヤー自身の設定がステージ側で上書きされることがあります。

主な設定項目:

| 項目 | 役割 | 値の条件・例 |
|---|---|---|
| `display.width`, `display.height` | ウィンドウの幅と高さ | 1以上の整数 |
| `display.fps` | 描画更新の目標回数 | 1以上の整数 |
| `gameplay.ball_speed` | ボールの速さ | 0より大きい数 |
| `gameplay.ball_size` | ボールの大きさ | 1以上の整数 |
| `gameplay.ball_initial_direction.x`, `.y` | 開始時のボール方向 | 数値。両方を0にはできません |
| `gameplay.paddle_speed` | パドルの移動速度 | 0より大きい数 |
| `gameplay.paddle_size.width`, `.height` | パドルの幅と高さ | 1以上の整数 |
| `stage_size.columns`, `rows` | 標準ステージの列数と行数 | 1以上の整数 |
| `standard_stage.block_hp` | 標準ブロックの耐久値 | 1以上の整数 |
| `standard_stage.score_per_layer` | 層を壊したときの得点 | 0以上の整数 |
| `break_image.split.columns`, `rows` | 画像の分割数 | 1以上の整数。元画像の幅・高さを超えないこと |
| `break_image.load_mode` | 画像背景の扱い | `keep_background` または `remove_background` |
| `break_image.background_tolerance` | 背景とみなす色差 | 0〜255の整数 |
| `playfield.fit` | 画像の表示方法 | `contain`、`cover`、`stretch` |
| `appearance.*_rgb` | 背景・ブロック・パドル・ボール・文字の色 | `[赤, 緑, 青]`。各値0〜255 |
| `appearance.overlay_font_size`, `score_font_size` | 画面メッセージとスコアの文字サイズ | 1以上の整数 |
| `appearance.hud.margin`, `padding` | HUDの画面端からの余白、文字まわりの余白 | 0以上の整数 |
| `appearance.hud.font_size` | ステージ名・状態表示の文字サイズ | 1以上の整数 |
| `appearance.hud.show_state`, `show_help` | READY/PLAYING状態とREADY時の操作説明を表示するか | `true` または `false` |
| `appearance.hud.start_help_text`, `move_help_text` | READY時に表示する開始・移動操作の説明 | 文字列 |
| `appearance.hud.placement` | HUDを置く場所 | `top` または `bottom` |
| `appearance.result_panel_width`, `result_panel_height` | CLEAR / GAME OVER パネルの最大サイズ | 正の整数（playfield内へ自動で縮小） |
| `appearance.result_panel_opacity` | 結果パネルの不透明度 | 0〜255 |
| `appearance.result_clear_title`, `result_game_over_title` | 結果見出し | 文字列 |
| `appearance.result_retry_text`, `result_stage_select_text` | 再挑戦・ステージ選択の操作案内 | 文字列 |
| `feedback.enabled`, `intensity` | ブロック命中演出の有効化・強さ | `true`/`false`、強さは0〜1 |
| `feedback.hit_duration`, `break_duration` | 通常命中・Layer破壊演出の表示時間（秒） | 0以上の数値 |
| `feedback.show_hp`, `show_layer_reveal`, `show_cell_destroyed` | 残りHP・下層露出・セル破壊の表示 | `true` または `false` |

RGB の例: 赤は `[255, 0, 0]`、白は `[255, 255, 255]` です。`playfield.fit` の `contain` は全体を収め、`cover` は領域を覆い、`stretch` は領域いっぱいに引き伸ばします。すべての既定値は `config/common.json` で確認できます。

### JSON 編集時の注意

- ゲームを終了してから編集し、保存後に再起動してください。
- JSON の文字列は二重引用符で囲みます。コメントや末尾の余分なカンマは書けません。
- 数値に引用符は付けません。例: `"columns": 12`
- `format_version` は `1` にし、ユーザー設定では `settings` の中に変更項目を書きます。
- 編集前にコピーを作っておくと元に戻せます。
- `../` を使ってステージフォルダの外にある画像を指定することはできません。
- 設定名や値が不正だとステージを読み込めません。エラーが出たら最後の編集を戻して確認してください。

### Python MOD について

`mods` に Python MOD を追加してイベントを利用できます。MOD は安全な実行環境に隔離されません。作成元を信頼できる MOD だけを使ってください。
