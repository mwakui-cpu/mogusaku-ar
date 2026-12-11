# モグサクAR v0.4（造形調整版）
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

## v0.2 の変更点
実際のGLBを差し替えました。卵型の連続した胴体、布地・短毛を模した色/法線テクスチャ、半目、襟・ポケット・ファスナー、円筒形で空洞のマグカップ。`preview.png` はこのGLBからCPUで描画した確認画像（生成AI画像ではありません。法線テクスチャの照明効果は未再現）。

公開方法はv0.1と同じです。ZIPを解凍して `mogusaku-ar` の**中身すべて**をリポジトリのルートへアップロードし、Pagesを有効にしてください。既存サイトは同名ファイルを更新します。カメラ・描画・音声はAndroid/iPhoneで再試験してください。

モデルのみ取得する場合は `assets/models/` の3ファイルを使用。Blenderでは「ファイル → インポート → glTF 2.0」。モデルを編集しなくてもサイトは公開できます。

設計図との同等性は未達です。手続き型メッシュで近づけた試作であり、画像から3Dを生成するAI、ボーン、GLB内のアニメーション、表情6種、USDZの事前生成は未実装。マーカーAR側の簡易動作（双葉・まばたき・口・持ち上げ）はJavaScriptで制御します。自由配置ARでは静止モデルです。

## v0.4
頭の輪郭、目の曲面、袖・手・足、背面縫い目、マグ文字、材質を調整。GLBは静止モデルで、マーカーARの簡易演出を維持しています。原画品質には未達。実機試験は未実施です。preview.png は実GLBのCPU描画で、PBR・ノーマルマップの完全再現ではありません。

## v0.4
衣装の厚み・襟の縁・ポケット縫い目・ファスナー・目元・マグ所持位置を改善。AI生成用の設計図切り出し画像と [高品質モデルへの移行手順](docs/HIGH_QUALITY.md) を追加。AI復元・実機試験は未実施。
