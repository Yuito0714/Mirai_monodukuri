# 調査の検索と更新

正本は [records.json](records.json)。[閲覧用一覧](README.md) は自動生成する。GitHub連携のないAIにはJSONを添付する。参照できた版か取得日を示し、取得できない情報は補わない。

## 依頼例

> research/records.json から T-03 を抽出し、交換部品、共有機材、会場展示の観点で比較。各案のID、確認日、出典URL、未検証の仮定を示し、最初の試作を1件提案して。採用済みとは扱わない。

## ローカルで探す

リポジトリ直下でPython 3.9以上を使う。追加パッケージ不要。複数語はすべてを含む記録を返す。

```sh
python3 research/catalog.py T-03
python3 research/catalog.py 旋回 摩擦
python3 research/catalog.py --due 2027-06-01
```

## 更新する

1. ID・URL・検索語で既存記録を確認。同じ論点は更新、別の論点は新しい固定IDを採番。IDは再利用しない。年度が異なる募集は別の記録にする。
2. 既存のJSON項目を複製し、関連タスクと検索語、出典の名称とURLを記入。fact は出典で確認した内容、proposal は工房の案、limit は適用限界、next は検証手順。checked は実際に資料を確認した日、review は次回の再確認目安。終了した募集の status は「募集終了」とする。
3. 期限が過ぎた記録を意思決定に使う前に出典を再確認する。リンク切れの場合は未確認と明示し、確認日を進めない。
4. 次の2コマンドを実行して、JSONと一覧を同じ変更に含める。チェックの対象は項目、ID、日付、タスク参照、URL形式、一覧との同期。サイトの到達性や内容の正しさは別途確認する。

```sh
python3 research/catalog.py --build
python3 research/catalog.py --check
```

更新や再調査の自動実行は設定していない。
