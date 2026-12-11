# 保守・制作
index.html はメニュー、viewer.html は通常3Dと自由配置AR、marker.html / marker.js はマーカーAR、print.html は印刷。assets/models 内のGLBは独立した3Dモデル。座標はY上、+Z正面、単位メートル。モグサク約26cm、マグ直径8cm・高さ9.4cm。マグ保持版は小さくしたカップを配置した静止ポーズ。Blenderのファイル→インポート→glTF 2.0で読み込み、編集してGLBに再出力可能。元の生成スクリプト source/build.py はPython + numpy + trimesh + Pillow（無料）。再生成時はDejaVu Sans Boldのパスを環境に合わせる。一般利用者はPython不要。

セリフは marker.js の lines を修正。踊り・飲むは全体の簡易モーションで、腕や口の個別アニメーションは未実装。骨格・表情モーフ・Blenderネイティブファイルは未作成。独自マーカーは試作パターン、実機認識未確認。予備Hiroは公式 https://ar-js-org.github.io/AR.js-Docs/marker-based/ から取得。依存: A-Frame 1.6.0、AR.js 3.4.7、model-viewer 4.0.0。外部依存先の稼働は未確認。更新時はバージョンを固定し全端末で回帰試験。

公開前にキャラクターの利用条件を確定する。コード・素材の再配布ライセンスは権利者の判断待ち（未指定）。外部ライブラリは各上流のライセンスに従う。

## v0.2 モデルの再生成（公開するだけなら不要）
Python 3環境で `python -m pip install numpy trimesh Pillow`、`python source/build.py`。文字の描画にはDejaVu Sans Condensed Boldのインストールが必要（コード中のフォントパスを環境に合わせて変更）。`source/build_v01.py` は比較用の旧版。`source/preview.py` は追加で numba と opencv-python が必要なCPU確認描画ツール。

GLBのノード名（Eye-1/Eye1、Pupil-1/Pupil1、Stem、LeafL/LeafR、Mouth、Mug_body/Mug_handle、Hand±1、Cuff±1）を変更するとマーカーARの部位動作が無効になるため、marker.jsも変更する。頂点位置を基準に動かす簡易方式であり、ボーン・スキンはない。別のモデルへの差し替えでは動作中心とスケールを調整する。

無料の高品質化手順：Blenderを https://www.blender.org/ から入手。glTFをインポートし、設計図を参照画像として読み込み、形状・襟・袖・顔の段差を調整、必要ならリトポロジー、UVと材質の修正。glTF 2.0（GLB）でエクスポートして既存ファイルと交換する。画像から3D生成する場合は https://github.com/VAST-AI-Research/TripoSR 等の公開コード・モデルの利用条件と実行環境を確認し、背景なし・単体の原画を入力する。GPUや無料クラウドの利用枠は保証しない。生成したメッシュはそのまま採用せず、穴・背面・双葉・目・作業着・マグの分離を点検する。このAI生成工程は今回未実施。

## v0.3
build.py は手続き的造形を再生成するコード。画像からのAI復元ではありません。Pythonの numpy、trimesh、Pillow と DejaVu Sans Condensed Bold フォント（コード内のパスを環境に合わせる）が必要です。preview.py には追加で OpenCV、Numba が必要です。公開のみの場合は不要です。

## v0.5 共通マスター
source/build.py は単体のマスターを一度生成し、所持版では腕・袖・手のみ差し替え、共通マグを一様倍率0.86で移動配置する。全GLBを再生成後 `python source/verify.py` を実行。退化面、単位法線、共通部品の頂点・面・法線、埋込テクスチャと材質の一致を検証する。法線は最終メッシュから再計算する。`source/preview.py` はCPU比較画像を生成する（PBR非再現）。ノーマルマップは表示異常の切り分けのため停止。再導入時は実機で検証する。

## v0.6 可動階層の再生成
Python環境で `python source/build.py`（静止GLBを再生成）→ `python source/animate.py`（可動階層とクリップを付与）→ `python source/verify.py` → `python source/verify_animation.py` の順に実行。animate.pyを同じGLBに二重適用しない。公開だけならPython不要。GLBはBlenderにインポート可能。可動部は剛体グループであり、スキン付き骨格ではない。動作名を変える際は viewer.html と marker.js の対応を確認する。

## v0.7
静止モデルを build.py で作り、animate.py、daily.py の順に実行する。daily.py は NumPy/SciPy を使用。既に可動化済みのモデルに再実行しない。motion.js は姿勢状態（held/free/parked/lying）と操作制限を共有する。肩・肘・手首は別ノードの剛体階層。スキニングなし。カップは独立ノード。接地高は静止メッシュの頂点を回転した最低点から算出する近似で、腕の姿勢変化や補間途中の干渉は保証しない。ビューアのクロスフェードとAR側のクロスフェードは実機で調整する。

## v0.8
review.js は独立再生の時刻・保持・中断管理、review-ui.js は model-viewer への時刻反映とメモ制御です。見せ場は review-ui.js の peaks に秒数で定義。通常演技画面は performance.html。造形は v0.7 のまま、source/refine_v08.py でアニメーショントラックを調整（v0.7 の GLB から一度だけ実行。繰返し適用不可）。node source/test_review.cjs で独立再生ロジックを試験。python source/verify_animation.py で GLB 構造検査。実ブラウザでの表示は別途受入試験が必要です。
