# 神奈川大生のミカタ（神奈川大学 MIKATA）

神奈川大学の公開シラバス（2026年度・12,466科目）を収録した時間割アプリ。
Web一式（repoルート）＋ Capacitor ネイティブ土台（native/）。

- 構築状態・未検証事項・残作業: BUILD-REPORT.md（机上検証のみ。「完成」ではない）
- Firebase未作成のためログインは未接続。GoogleService-Info.plist 本物が無い間、
  native/check-native-prereqs.sh がビルドを止める（設計どおり）。
- 再生成: `python3 tools/gen_courses.py && python3 tools/build_web.py`
  （入力は ~/workspace/kanagawa-research/data の収集データ）
