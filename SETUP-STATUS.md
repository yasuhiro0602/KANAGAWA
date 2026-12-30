# 神奈川 アカウント側セットアップ状況

- 2026-12-27: Firebaseプロジェクト作成済み（a2023001softbank0602@gmail.com）
  - プロジェクト名/ID: kanagawa-no-mikata
  - プロジェクト番号: 76604166786
  - Google Analytics: 有効（Default Account for Firebase）
  - iOSアプリ登録済み: com.kanagawa.mikata / Kanagawa Mikata
  - GoogleService-Info.plist: 取得済み・検証済み（BUNDLE_ID com.kanagawa.mikata / PROJECT_ID kanagawa-no-mikata、account-setup/ に保管）
  - 続いて Authentication(Google/Apple)有効化・Firestore作成・Webアプリ登録を依頼済み（2026-12-27）
- 残: plist取得 → Auth(Google/Apple)有効化・Firestore作成 → Apple App ID/profile/ASC → GitHub Secrets → パッケージ再発行 → push → CI → 実機
- 2026-12-27: Authentication Google/Apple 両方有効化済み（Appleはネイティブ用に空欄保存可だった）
- 2026-12-27: Firestore 作成済み（asia-northeast1、本番モード、(default)）
- 2026-12-27: Webアプリ登録済み（Kanagawa Mikata Web）。firebase-config.js と index.html の firebaseConfig に実値を反映済み（ローカル作業）
- 2026-12-27: plist再取得（Google有効化後の版）・APIキーのリファラ許可リスト・Firestoreルール公開を依頼中
- 2026-12-27: plist再取得済み（CLIENT_ID/REVERSED_CLIENT_ID入り）。native に配置＋Info.plistへURLスキーム追加、プレースホルダ除去
- 2026-12-27: APIキー（Browser key）リファラ許可リスト設定済み（capacitor://localhost/*, https://localhost/*, http://localhost/*, firebaseapp.com）
- 2026-12-27: Firestoreルール公開済み（コンソール履歴 20:00 の版）
- 2026-12-27: check-native-prereqs OK / audit_native_vs_sophia hard差分なし / sync-www後のwwwハッシュ一致
- 2026-12-27: Apple側を開始（App ID com.kanagawa.mikata + Sign in with Apple、プロファイル Kanagawa Mikata App Store 作成を依頼中）
- 共有シークレットキット: 明治の secrets-kit（distribution.p12 / AuthKey_2666M3D6A3.p8）が流用可能。KANAGAWA用はプロファイル取得後に組む
- 2026-12-27: App ID登録済み（com.kanagawa.mikata、Sign in with Apple primary）。プロファイル「Kanagawa Mikata App Store」作成・取得・検証済み（app id 58RP7QNSTN.com.kanagawa.mikata、期限2027-12-14 UTC、App Store用）
- 2026-12-27: secrets-kit 組み立て済み（共有 distribution.p12 + AuthKey_2666M3D6A3.p8 + 神奈川プロファイル）→ kanagawa-secrets-kit.zip
- 2026-12-27: 最終パッケージ kanagawa-native-second-20261227.zip（MD5 ff725a60…）作成。本物plist入り・placeholder無し。前パッケージ first は使用禁止
- 2026-12-27: ASCアプリ作成済み「神大生のミカタ」Apple ID 6852717064 / SKU kanagawa-mikata / 提出準備中
- 残（康裕側）: GitHub Secrets 7件登録（キット使用）→ push（1行ブロック）→ Actions手動Run → TestFlight → 実機確認（ログイン等）

## 2026-12-27 evening — CI runs
- Run #1 (52101657146): failed at Install signing certificate — P12_PASSWORD secret had been registered EMPTY (user pressed Enter through the Read-Host prompts). Kit v2 (register-secrets.ps1, zero-typing, values embedded in file) re-registered all 7 secrets correctly.
- Run #2 (52106796530): Archive exit 65 — profile "Kanagawa Mikata App Store" had been created with the WRONG distribution cert (SHA1 1DC1FE83..., expires 2027/12/15 JST, detail ID 563STTR5RW) instead of the shared p12 cert (SHA1 02D66621..., serial 57E1A96D...DF69F, expires 2027/12/14 UTC). Profile edited 21:20 JST to the correct cert, re-downloaded, fingerprint verified == p12 cert. Kit v3 = same script + fixed profile.
- Remaining: user runs kit v3 script, then fresh Run workflow. Then TestFlight + device login proof.
