# Breakout Forge Stage Editor

独立したステージ作成 GUI です。BreakoutForge.exe には含まれず、ゲーム本体とは別に起動します。

## Windows 向け実行ファイルを作る

プロジェクトの開発用 Python 環境で PyInstaller と Pillow を利用できる状態にして、リポジトリのルートから実行します。

```bat
python -m scripts.build_stage_editor
```

生成先:

```text
tools/stage_editor/dist/BreakoutForgeStageEditor.exe
```

ゲーム本体の Windows ビルドは従来どおり `python -m scripts.build_windows` です。ステージエディターのビルドは専用スクリプトと専用の `build` / `dist` 出力先を使い、ゲーム本体のビルド成果物を削除・上書きしません。

## 使い方

1. `BreakoutForgeStageEditor.exe` を起動します。
2. 標準ブロックを作るか、画像ステージなら「画像を追加…」から画像を読み込みます。画像を追加すると自動で画像ステージになります。
3. ID、表示名、何ステージ目かを表す正の整数、分割数、必要ならボール速度などを設定します。
4. 画像ステージではレイヤー順と耐久値を調整します。右側でプレビューを確認します。
5. `別名で保存…` を押し、ゲームの `stages` フォルダを選びます。
6. 「保存してゲームで試す」を押すと、保存したステージでゲームを起動します。手動なら `BreakoutForge.exe --stage <ステージID>` で起動できます。

画像ステージの画像は保存先ステージフォルダへコピーされます。「ステージフォルダを開く…」から既存ステージのフォルダを選んで編集し、保存することもできます。ステージ番号だけを変更しても、既存のステージ設定や画像はそのまま引き継がれます。
