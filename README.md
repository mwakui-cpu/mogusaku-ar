# モグサクAR v0.5（共通マスター・描画整合性改善版）
昭和地区事務改善検討WGの非公式マスコット。GitHub Pages向け。ビルド不要。

## 公開する（初心者向け）
1. https://github.com/ で無料アカウントを作る。
2. New repository → 名前 `mogusaku-ar` → Public → Create repository。
3. ZIPを解凍し、内側の `mogusaku-ar` フォルダの中身（index.html、assetsフォルダ等）を Add file → Upload files でアップロード。Commit changes。ZIPそのものを上げない。フォルダ構造を維持する。
4. Settings → Pages → Source: Deploy from a branch → main → /(root) → Save。
5. Pagesに表示される HTTPS URL（例 https://ユーザー名.github.io/mogusaku-ar/）を開く。
6. まずPCで3Dビューア、次にスマートフォンで自由配置AR、最後に印刷マーカーを試す。
7. `print.html` をPCで印刷（黒枠一辺10cm目安）。スマートフォンで `marker.html` → カメラを開始 → 許可 → マーカーに向ける。
8. 公開URLのQRコードはChromeのページ共有機能等で作成（URL確定後）。QRとARマーカーは別物。

詳細は docs/TEST.md、docs/MAINTENANCE.md。GitHub公式: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## 無料の範囲・制約
公開リポジトリでGitHub Pagesを使用。外部CDNへの通信必須。AR対応端末、HTTPS、カメラ許可が必要。iOS Quick Lookはmodel-viewerの自動USDZ変換を利用（静止モデル）。非対応端末は3Dビューアで確認。実機未検証。公開リポジトリから素材を取得できることに注意。公開前に素材の利用条件と所属組織のルールを確認。

## v0.5 の変更点
- 単体と所持版で共通の頭・胴・顔・衣装・足・双葉を使用。腕・袖・手のみポーズを変更。
- マグは単体のメッシュを一様拡大縮小・移動して配置。白い非金属材質を共有。
- 面積ゼロの三角形を除去し、法線を検査。凹凸が強すぎたノーマルマップを暫定停止し、1024pxの微細な色テクスチャへ変更。
- `compare.html` で正面・斜め・側面・背面を同条件で比較できる（単体マグのみ倍率変更）。通常ビューアは自動回転を停止。
- `preview.png` は実GLBからのCPU描画。WebGL/PBRの見え方とは異なる。

既存サイトでは全ファイルを上書きしてください。特に assets/models の3ファイル、viewer.html、compare.html、marker.html、marker.js。公開後に古い表示が残る場合は再読み込みしてください。

実機試験、CDN依存の実際のWebビューア試験、原画と同等の造形、骨格アニメーション、6表情、画像からのAI復元は未達・未実施。マーカーARの簡易演出は従来のコードを維持しています。自由配置ARは静止モデルです。

## v0.6 可動モデル試作
既存の公開リポジトリに一式を上書きしてください。3Dビューアで「モデル」を選択し、表情・動作ボタンを押します。マーカー型ARでも表情、待機、飲む、踊る、話すを試せます。寝転がる・起きるは単体モデルのビューアで確認してください。マーカーレスARの動作対応は端末のAR方式に依存します。
今回のGLBは部品の可動階層とキーフレームを内蔵します。スキニング・モーフターゲット・本格的な握り動作は未実装です。表情・飲む・寝転がる動作は暫定表現です。スマートフォンと実ブラウザでの確認が必要です。

## v0.7 日常動作
GitHub Pagesの既存リポジトリへZIPを解凍した中身を上書きしてください。追加契約不要。3DビューアとマーカーARで、所持版は「置く→ごろん→寝たまま休む→起きる→拾う」の順に操作します。頬杖・腕組みもカップを置いてから選択します。操作中は次の操作を制限します。話すボタンは端末の読み上げ開始から終了まで簡易口パクを繰り返します。音素単位の同期ではありません。ネイティブARでは独自操作が利用できない場合があります。
