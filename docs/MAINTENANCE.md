# 保守・制作
index.html はメニュー、viewer.html は通常3Dと自由配置AR、marker.html / marker.js はマーカーAR、print.html は印刷。assets/models 内のGLBは独立した3Dモデル。座標はY上、+Z正面、単位メートル。モグサク約26cm、マグ直径8cm・高さ9.4cm。マグ保持版は小さくしたカップを配置した静止ポーズ。Blenderのファイル→インポート→glTF 2.0で読み込み、編集してGLBに再出力可能。元の生成スクリプト source/build.py はPython + numpy + trimesh + Pillow（無料）。再生成時はDejaVu Sans Boldのパスを環境に合わせる。一般利用者はPython不要。

セリフは marker.js の lines を修正。踊り・飲むは全体の簡易モーションで、腕や口の個別アニメーションは未実装。骨格・表情モーフ・Blenderネイティブファイルは未作成。独自マーカーは試作パターン、実機認識未確認。予備Hiroは公式 https://ar-js-org.github.io/AR.js-Docs/marker-based/ から取得。依存: A-Frame 1.6.0、AR.js 3.4.7、model-viewer 4.0.0。外部依存先の稼働は未確認。更新時はバージョンを固定し全端末で回帰試験。

公開前にキャラクターの利用条件を確定する。コード・素材の再配布ライセンスは権利者の判断待ち（未指定）。外部ライブラリは各上流のライセンスに従う。
