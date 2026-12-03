# ぷにぷに周回依頼・進行管理Bot

このBotはDiscord上で依頼受付・進捗記録・完了通知を行います。ゲーム画面の自動操作や自動周回は行いません。

## コマンド
- `/request enemy target` : 依頼登録
- `/requests` : 依頼一覧
- `/progress request_id count` : 進捗更新
- `/complete request_id` : 完了にする

## Render
1. GitHubリポジトリにこのフォルダ内のファイルをアップロード
2. Renderで New + → Blueprint を選び、GitHubリポジトリを接続
3. `DISCORD_TOKEN` にDiscord Developer Portalで発行したBot Tokenを設定
4. Deploy

Bot Tokenは公開リポジトリやチャットに貼らず、Renderの環境変数だけに保存してください。
