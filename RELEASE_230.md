# 2.3.0 公開と復元

基点と保存用ブランチ backup/v2.2.0-pre-rebuild は 547f26f2950e0f04399dcb3ad1221b93bcc5186b。保存用ブランチへの push、削除、上書きを行わない。

## 端末ごとのセーブ

同じブラウザ・配信元で新版を開くと、各スロット N（1,2）の tanksSolo.playerN を文字列のまま tanksSolo.backup.v220.playerN に初回のみ保存。元キーはそのまま残す。以後の新版は tanksSolo.v230.playerN で独立して進む。旧機体・改造費は旧ポイント残高と合わせてコインに戻し、最初の49面分も遡及加算。旧版への切り戻し中の進行は旧キーのみ更新され、再公開時には既存の新版記録を優先する。双方向の合算は行わない。サイトデータを消すと全形式を失う。

## 切り戻し

1. 公開直後の統合コミットを git revert -m 1 で打ち消し、差分が基点と一致することを確認して main に反映。後続変更がある場合は別ブランチで競合と差分を確認する。
2. Pages のビルド完了後、オンラインで他のタブを閉じ、配信元で navigator.serviceWorker.getRegistration().then(r=>r.update()) を実行。更新が有効化されたら再読み込み。タイトル 2.2.0、キャッシュ tanks-game-shell-220、オフライン再起動を確認。再公開は 2.3.0 と tanks-game-shell-230。ストレージ全消去は禁止。
3. 通常は残してある旧キーをそのまま使用。初回移行時に戻す場合のみ現在の旧キーを別途退避し、以下を旧版のコンソールで対象スロットだけ実行する。旧版で移行後に進めた分は退避先に残る。

```js
{
  const n = 1; // 2番の場合は2
  const key = 'tanksSolo.player' + n;
  const snapshot = localStorage.getItem('tanksSolo.backup.v220.player' + n);
  if (snapshot === null) throw Error('原本なし');
  JSON.parse(snapshot);
  const current = localStorage.getItem(key);
  if (current !== null) localStorage.setItem(key + '.beforeRestore.' + Date.now(), current);
  localStorage.setItem(key, snapshot);
  location.reload();
}
```

## 公開前の試験

localhost:8123 で tests/browser.py、tests/review.py、tests/balance.py を再実行。node tests/missions.cjs と python tests/rollback.py も実施。[ログ](review/release230.log)。旧版と新版を同一オリジンで切り替える復元試験では、展開日時の逆転による誤った304応答を避けるため両方の実ファイルを毎回配信した。実機・別端末間通信と参考画像原本の取得は未完了。
