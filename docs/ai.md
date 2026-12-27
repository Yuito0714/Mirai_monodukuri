# AIサービス間の引き継ぎ

GitHub上の main が共有元。各サービスが受け取るのは、アクセスできるファイルと明示した依頼。別サービスの会話は同期されない。

## 読み込む

- ChatGPT・Claude・Gemini・Museなどでは、利用できるGitHub連携でこのリポジトリを指定する。連携がない場合は [README](../README.md) と下記のファイルを添付する。URLを渡しただけで読めたかは、参照した内容で確認する。
- Codexなどローカルで動くツールでは、下記のコマンドで取得したフォルダを開く。既にある場合は未保存の変更を確認してから最新版に更新する。

```sh
git clone https://github.com/Yuito0714/Mirai_monodukuri.git
cd Mirai_monodukuri
git rev-parse HEAD
```

## どのAIにも渡せる依頼文

```text
https://github.com/Yuito0714/Mirai_monodukuri の main を参照してください。
AGENTS.md、docs/context.md、TASKS.md、HANDOFF.md の順に読み、
参照できた版、T-03 の完了条件、まだ決まっていないことを1つ答えてください。
取得できないファイルは推測せず、名前を挙げてください。今回は読み取りだけです。
```

## 別のAIへ渡す

1. 編集できる場合はタスクごとのブランチに成果物と引き継ぎを保存し、PRで確認する。編集できない場合は変更対象のパスと本文を出力してもらう。
2. 反映前ならPRのブランチとコミットID、反映後なら最新の main を次のAIに指定する。添付で使う場合は変更したファイルを再添付する。
3. 次のAIに既存案の懸念点と検証方法を出してもらう。人が採否を決めたら [決定記録](decisions.md) に理由を残す。
