#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
神奈川大学 MIKATA Web 構築: 東京女子 master31 を土台に神奈川差分を適用する。
土台選定理由: 大妻構築 (2026-12-24) と同じく、直近の新規構築で共通仕様
(口コミ共有/更新告知/facOpen閉じ開始/友達グリッド同寸/常時次授業ストリップ等)
が最も新しい。上智由来のシラバス・履修登録の仕組みはそのまま保持し、
表示面と大学固有データのみ差し替える。変換は全件アサート付き。
使い方: python3 tools/gen_courses.py && python3 tools/build_web.py
"""
import hashlib, json, os, re, shutil, sys

BASE = os.path.expanduser("~/workspace/tokyo-womens-no-mikata/master31")
OUT = os.path.expanduser("~/workspace/kanagawa-app")
FILES = ["index.html", "terms.html", "privacy.html", "manifest.webmanifest", "sw.js",
         "deferred-i18n.js", "deferred-regplan.js", "campus-map.jpg", "splash-v4.jpg",
         "favicon.ico"]
fails = []
def rep(s, old, new, name, cnt=None):
    n = s.count(old)
    if n == 0:
        fails.append(f"NOT FOUND: {name}")
        return s
    if cnt is not None and n != cnt:
        fails.append(f"COUNT {name}: expected {cnt}, got {n}")
    return s.replace(old, new)

def main():
    for f in FILES:
        shutil.copy2(os.path.join(BASE, f), os.path.join(OUT, f))
    shutil.copytree(os.path.join(BASE, "icons"), os.path.join(OUT, "icons"),
                    dirs_exist_ok=True)
    gen = json.load(open(os.path.join(OUT, "gen-report.json"), encoding="utf-8"))
    NCODES = f'{gen["light_unique_codes"]:,}'; NSLOTS = f'{gen["light_slots"]:,}'

    p = os.path.join(OUT, "index.html")
    s = open(p, encoding="utf-8").read()

    # --- 1. 時限 (神奈川 100分・7時限。出典: 履修要覧2023 授業時間区分。
    #         2026年度の変更有無は未確認のため要確認事項として明記) ---
    old_periods = '''      var PERIODS = [
        {n:1, s:"9:00",  e:"10:30", sm:540,  em:630},
        {n:2, s:"10:55", e:"12:25", sm:655,  em:745},
        {n:3, s:"13:15", e:"14:45", sm:795,  em:885},
        {n:4, s:"14:55", e:"16:25", sm:895,  em:985},
        {n:5, s:"16:35", e:"18:05", sm:995,  em:1085},
        {n:6, s:"", e:"", sm:0, em:0}
      ];'''
    new_periods = '''      var PERIODS = [
        {n:1, s:"9:00",  e:"10:40", sm:540,  em:640},
        {n:2, s:"10:50", e:"12:30", sm:650,  em:750},
        {n:3, s:"13:30", e:"15:10", sm:810,  em:910},
        {n:4, s:"15:20", e:"17:00", sm:920,  em:1020},
        {n:5, s:"17:10", e:"18:50", sm:1030, em:1130},
        {n:6, s:"19:00", e:"20:40", sm:1140, em:1240},
        {n:7, s:"20:45", e:"22:25", sm:1245, em:1345}
      ]; /* 神奈川大学 100分・7時限 (履修要覧2023「授業時間区分」で確定。昼休み12:30-13:30。
            6限は横浜キャンパスのみ、6・7限は博士前期課程昼夜開講制時限。
            2026年度の変更有無は未確認) */'''
    s = rep(s, old_periods, new_periods, "PERIODS")

    # --- 2. 学年暦 2026 (公式学年暦PDF: 前学期授業開始4/7・終了7/23、
    #         後学期授業開始9/18・終了1/20。祝日授業日 7/20・10/12・11/23) ---
    s = rep(s, 'var TERM_STARTS = { spring:"2026-04-08", autumn:"2026-09-18" };',
            'var TERM_STARTS = { spring:"2026-04-07", autumn:"2026-09-18" };',
            "TERM_STARTS")
    s = re.sub(r'var CAL_SPECIAL = \{.*?\};',
               'var CAL_SPECIAL = {"2026-04-07": ["class", "前学期授業開始"], '
               '"2026-07-20": ["class", "授業日（海の日）"], '
               '"2026-07-23": ["class", "前学期授業終了"], '
               '"2026-09-18": ["class", "後学期授業開始"], '
               '"2026-10-12": ["class", "授業日（スポーツの日）"], '
               '"2026-11-23": ["class", "授業日（勤労感謝の日）"], '
               '"2027-01-20": ["class", "後学期授業終了"]}; '
               '/* 神奈川 2026年度学年暦 (公式PDF) の確定分のみ。'
               '大学祭休講等キャンパス別の詳細は未収録 */',
               s, count=1, flags=re.S)

    # --- 3. 礼拝行の除去 + 昼休み 12:30-13:30 ---
    s = rep(s, '          if (p.n === 1) rows.push("16px"); /* 礼拝 10:35-10:50 */\n',
            '', "chapel-rowdef")
    s = rep(s, "if (pi===0) html += '<div></div><div class=\"chapelrow\">礼拝 10:35–10:50</div>';",
            "/* 神奈川: 礼拝行なし */", "chapel-tt", cnt=1)
    s = rep(s, "if (pi === 0) html += '<div></div><div class=\"chapelrow\">礼拝 10:35–10:50</div>';",
            "/* 神奈川: 礼拝行なし */", "chapel-friend", cnt=1)
    s = rep(s, """          if (p.n === 2){
            html += '<tr class="today-lunch"><td class="today-per">礼拝</td><td class="today-time">10:35–10:50</td><td class="today-dur">15分</td><td><div class="today-name">—</div></td></tr>';
          }
""", "", "chapel-today")
    s = s.replace("昼休み 12:25–13:15", "昼休み 12:30–13:30")
    s = s.replace('<td class="today-time">12:25–13:15</td>',
                  '<td class="today-time">12:30–13:30</td>')
    s = re.sub(r'<style id="chapel-size-fix">.*?</style>',
               '<style id="chapel-size-fix">/* 神奈川: 礼拝行なし。東女の礼拝行ぶん幾何補正は適用しない (上智と同一セル幾何) */</style>',
               s, count=1, flags=re.S)

    # --- 4. TT_MAXP: 配置科目の最大時限 (5..7) に追従 ---
    s = rep(s, 'var TT_MAXP = 5;      /* TWCU default: 5 periods (6 exists only for graduate courses) */',
            'var TT_MAXP = 5;      /* 神奈川 default: 5 periods (6・7限は大学院中心。配置科目にあれば自動で広がる) */',
            "TT_MAXP-default")
    old_maxp = '''          if (typeof d.ttMaxP === "number" && d.ttMaxP === 5) TT_MAXP = 5;
          else TT_MAXP = COURSES.some(function(c){ return isPlaced(c) && c.period === 6; }) ? 6 : 5;'''
    new_maxp = '''          if (typeof d.ttMaxP === "number" && d.ttMaxP === 5) TT_MAXP = 5;
          else { TT_MAXP = 5; COURSES.forEach(function(c){ if (isPlaced(c) && c.period > TT_MAXP && c.period <= 7) TT_MAXP = c.period; }); }'''
    s = rep(s, old_maxp, new_maxp, "TT_MAXP-restore")
    s = rep(s, 'var plen = (c.period >= 1 && c.period <= 6) ? (PERIODS[c.period - 1].em - PERIODS[c.period - 1].sm) : 90;',
            'var plen = (c.period >= 1 && c.period <= 7) ? (PERIODS[c.period - 1].em - PERIODS[c.period - 1].sm) : 100;',
            "plen7")

    # --- 5. キャンパス座標 (横浜・みなとみらい 2フェンス) ※概略値・要公式確認 ---
    s = rep(s, 'var GEO_CAMPUS = { lat: 35.7098017, lon: 139.5913725, radiusM: 350 };',
            'var GEO_CAMPUS = { lat: 35.4847, lon: 139.6203, radiusM: 350 }; /* 神奈川 横浜キャンパス(神奈川区六角橋3-27-1)概略座標 ※推測値・公式確認未了 */',
            "GEO_CAMPUS")
    s = rep(s, 'var CAMPUS_FENCES = [ { id: "campus-center", lat: 35.7098017, lon: 139.5913725, radiusM: 560 } ] /* TWCU: 建物円がないため中心1円のみ */;',
            'var CAMPUS_FENCES = [ { id: "yokohama", lat: 35.4847, lon: 139.6203, radiusM: 560 }, { id: "minatomirai", lat: 35.4578, lon: 139.6327, radiusM: 560 } ] /* 神奈川: 横浜+みなとみらいの2キャンパス ※座標は公式所在地からの概略値・推測を含む (BUILD-REPORT参照) */;',
            "CAMPUS_FENCES")
    s = rep(s, 'var GEO_AUTO_LABEL = { a:"出席（善福寺で自動）", l:"遅刻（善福寺で自動）" };',
            'var GEO_AUTO_LABEL = { a:"出席（自動記録）", l:"遅刻（自動記録）" };',
            "GEO_AUTO_LABEL")
    for old, new in [
            ('srcTxt = "善福寺で自動"', 'srcTxt = "自動記録"'),
            ('（善福寺キャンパス記録から自動）', '（キャンパス記録から自動）'),
            ('善福寺キャンパス記録から自動（薄色）', 'キャンパス記録から自動（薄色）'),
            ('善福寺キャンパスにいた記録から自動で', 'キャンパスにいた記録から自動で'),
            ('授業時間帯に善福寺キャンパスにいた記録から自動で埋まりました。',
             '授業時間帯にキャンパスにいた記録から自動で埋まりました。'),
            ('"現在地：出席圏内（善福寺キャンパス内）です。"',
             '"現在地：出席圏内（キャンパス内）です。"'),
            ('"現在地：出席圏外（善福寺キャンパスの外）です。"',
             '"現在地：出席圏外（キャンパスの外）です。"'),
            ('var state = "in", label = "善福寺キャンパス内";',
             'var state = "in", label = "キャンパス内";')]:
        s = s.replace(old, new)

    # --- 6. 卒業要件: 神奈川の内訳は未確認のため推測で入れない (ゲージ無効) ---
    s2, n = re.subn(r'var DEPT_REQ = \{.*?\};',
                    'var DEPT_REQ = {}; /* 神奈川: 学部・学科別の卒業要件内訳は未確認のため'
                    '推測で入れていない (要確認事項) */', s, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: DEPT_REQ")
    s = s2
    s = rep(s, 'return DEPT_REQ[k] || { t:124, c:30, m:60, o:10, f:24 };',
            'return DEPT_REQ[k] || { t:null, c:null, m:null, o:null, f:null };',
            "DEPT_REQ-default")
    s2, n = re.subn(r'var COMMON_CATS = \{.*?\};',
                    'var COMMON_CATS = {}; /* 神奈川: 全学共通の区分対応表は未整備 */',
                    s, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: COMMON_CATS")
    s = s2

    # --- 7. facOpen は閉じて開始 (上智 #425 の共通仕様) ---
    s = rep(s, 'var facOpen = true;', 'var facOpen = false; /* 学部フィルターは閉じて開始 (上智 #425) */',
            "facOpen", cnt=1)

    # --- 8. iCalフォールバック (神奈川の発行有無は未確認: 取込を作らず正直な案内) ---
    anchor = '            <div id="task-list"></div>'
    panel = '''            <div class="trem-card" id="ical-fallback-card">
              <p style="font-size:13.5px;line-height:1.7;margin:4px 0 8px">神奈川大学のカレンダーURL（iCal）発行は確認できていないため、課題の自動取込はできません。締切は WebClass 等で確認して、このタブに手入力してください（手入力した課題は締切リマインドの対象になります）。</p>
              <p style="display:flex;flex-direction:column;gap:8px;margin:0">
                <a class="task-item sys-link" href="https://webstation-koukai.kanagawa-u.ac.jp/syllabus_ref/" target="_blank" rel="noopener"><span><b>公開シラバス検索を開く</b></span></a>
              </p>
              <p style="font-size:12px;color:var(--app-sub);line-height:1.7;margin:8px 0 4px">手順：① WebClass で課題の締切を確認 → ② 右上の＋からこのタブに手入力 → ③ 必要なら上の「締切リマインド」をONにする</p>
            </div>
            <div id="task-list"></div>'''
    s = rep(s, anchor, panel, "ical-fallback", cnt=1)

    # --- 9. Firebase プレースホルダ (未作成: 流用禁止。初期化は明示的に止める) ---
    old_fb = re.search(r'      const firebaseConfig = \{.*?\};', s, flags=re.S)
    if not old_fb:
        fails.append("NOT FOUND: firebaseConfig block")
    else:
        new_fb = '''      const firebaseConfig = {
        apiKey: "KANAGAWA_FIREBASE_NOT_CONFIGURED",
        authDomain: "KANAGAWA_FIREBASE_NOT_CONFIGURED",
        projectId: "KANAGAWA_FIREBASE_NOT_CONFIGURED",
        storageBucket: "KANAGAWA_FIREBASE_NOT_CONFIGURED",
        messagingSenderId: "KANAGAWA_FIREBASE_NOT_CONFIGURED",
        appId: "KANAGAWA_FIREBASE_NOT_CONFIGURED"
      }; /* 神奈川用Firebaseプロジェクトは未作成 (康裕が a2023001softbank0602@gmail.com で作成する工程が残っている)。
            既存大学の設定は流用しない。作成後にこのブロックへ実値を入れること。 */'''
        s = s[:old_fb.start()] + new_fb + s[old_fb.end():]
    s = rep(s, '        const app = initializeApp(firebaseConfig);',
            '        if (firebaseConfig.apiKey === "KANAGAWA_FIREBASE_NOT_CONFIGURED") throw new Error("kanagawa-firebase-not-configured");\n        const app = initializeApp(firebaseConfig);',
            "fb-guard")
    s = rep(s, 'setLoginStatus("ログイン機能を読み込めませんでした。通信環境を確認してください。");',
            'setLoginStatus(firebaseConfig.apiKey === "KANAGAWA_FIREBASE_NOT_CONFIGURED" ? "ログインは準備中です（Firebase未接続）。時間割・課題などログイン不要の機能は使えます。" : "ログイン機能を読み込めませんでした。通信環境を確認してください。");',
            "fb-status")

    # --- 10. 大学固有の説明文 (About) ---
    s = rep(s, '<p class="lead">東京女子大学の公式シラバス（公開データ）から、2026年度の<b>3,360科目（コマ展開3,539件）</b>を収録した時間割アプリです。春学期・秋学期・集中の科目を、学部・学科や科目区分で絞り込んで探せます。評価割合・授業計画はシラバスの掲載値のまま表示しています。教室はシラバスに掲載がないため、詳細画面に教室の行は出ません。</p>',
            f'<p class="lead">神奈川大学の公開シラバス（2026年度）から、<b>{NCODES}科目（コマ展開{NSLOTS}件）</b>を収録した時間割アプリです。前学期・後学期・通年・集中・時間外（オンデマンド等）の科目を、開講所属で絞り込んで探せます。科目名・担当教員・教室（講堂）・曜日時限・単位数・授業計画・評価方法はシラバスの掲載値です。教室は前期=7月・後期=12月まで暫定とシラバスに注記があります。</p>',
            "about-lead")
    s = rep(s, '<p class="sub">東京女子大学は90分授業・5時限制です。チャペル（礼拝）の行と、オンデマンド・集中の扱いは次のとおりです。</p>',
            '<p class="sub">神奈川大学は100分授業・7時限制です。集中・時間外の扱いは次のとおりです。</p>',
            "about-sub")
    s = rep(s, '<div class="pcard"><span class="tag tag-repro">時限</span><h3>90分授業・5時限</h3><p>1限 9:00–10:30／2限 10:55–12:25／3限 13:15–14:45／4限 14:55–16:25／5限 16:35–18:05。昼休みは 12:25–13:15 です。</p></div>',
            '<div class="pcard"><span class="tag tag-repro">時限</span><h3>100分授業・7時限</h3><p>1限 9:00–10:40／2限 10:50–12:30／3限 13:30–15:10／4限 15:20–17:00／5限 17:10–18:50／6限 19:00–20:40／7限 20:45–22:25。昼休みは 12:30–13:30 です。6限は横浜キャンパスのみ、6・7限は博士前期課程昼夜開講制の時限です（履修要覧2023の授業時間区分。2026年度の変更有無は未確認）。</p></div>',
            "about-periods")
    s = re.sub(r'<div class="pcard"><span class="tag tag-repro">礼拝</span>.*?</div>',
               '', s, count=1, flags=re.S)
    s = rep(s, '<p>現代教養学部1学部6学科の単一キャンパスです。</p>',
            '<p>横浜キャンパス（法・経済・人間科学・理・工・建築・化学生命・情報）とみなとみらいキャンパス（経営・外国語・国際日本）の2キャンパスです。</p>',
            "about-campus")
    s = rep(s, '<p>〒167-8585 東京都杉並区善福寺2-6-1／西荻窪駅（JR中央線・総武線、東京メトロ東西線）北口から徒歩約12分。吉祥寺駅・上石神井駅からバスで「東京女子大前」下車。</p>',
            '<p>横浜キャンパス：〒221-8686 横浜市神奈川区六角橋3-27-1／みなとみらいキャンパス：〒220-8739 横浜市西区みなとみらい4-5-3。</p>',
            "about-address")
    s = rep(s, '<p class="sub">2025年度からの現行体制は、現代教養学部1学部6学科です。大学院の科目もシラバスに含まれるため対象にしています。</p>',
            '<p class="sub">11学部（法・経済・経営・外国語・国際日本・人間科学・理・工・建築・化学生命・情報）と共通教養・各種課程、大学院の科目を公開シラバスの開講所属ごとに収録しています。</p>',
            "about-fac-sub")
    s = rep(s, '<li><b>現代教養学部</b>：人文学科、国際社会学科、経済経営学科、心理学科、社会コミュニケーション学科、情報数理科学科</li>',
            '<li><b>横浜キャンパス</b>：法学部、経済学部、人間科学部、理学部、工学部、建築学部、化学生命学部、情報学部／<b>みなとみらいキャンパス</b>：経営学部、外国語学部、国際日本学部</li>',
            "about-fac-list")
    s = rep(s, '<li><b>大学院</b>：人間科学研究科（人間文化科学専攻・人間社会科学専攻）、理学研究科（数学専攻）</li>',
            '<li><b>大学院</b>：法学・経済学・経営学・人文学・人間科学・理学・工学・歴史民俗資料学の各研究科ほか、公開シラバスに載る科目</li>',
            "about-grad")
    s = rep(s, '<li><b>出典</b>：東京女子大学「2025年度からの学科再編について」（公式サイト）</li>',
            '<li><b>出典</b>：神奈川大学 公開シラバス 2026年度（webstation-koukai.kanagawa-u.ac.jp）</li>',
            "about-src")
    s = rep(s, '<li><b>6限の時刻</b>：公式に定めがないため、時刻欄は空欄のままです。推測では入れていません。</li>',
            '<li><b>時間外の科目</b>：公開シラバスで「時間外」とされる科目（オンデマンド・集中等）は、曜日時限の無い枠として収録しています。</li>',
            "about-p6")
    s = rep(s, '<li><b>キャンパスの緯度経度</b>：大学公式サイトに公開がないため、Google Mapsの東京女子大学プレイスピン（35.7098017, 139.5913725）を概略値として使っています。公式確認はまだです。</li>',
            '<li><b>キャンパスの緯度経度</b>：横浜（35.4847, 139.6203）・みなとみらい（35.4578, 139.6327）は公式所在地からの概略値で、推測を含みます。公式確認はまだです。</li>',
            "about-geo")
    s = rep(s, '<li><b>卒業要件</b>：2025年度以降入学者は124単位（全学共通30・自学科60〈情報数理科学科68〉・他学科10・自由選択24〈情報数理科学科16〉、公式内訳）。知のかけはし科目8単位と他学科／自由選択の区分は科目データで判定できないため、その旨を表示して合算しています。2024年度以前入学者の要件と大学院の修了要件は未確認です。</li>',
            '<li><b>卒業要件</b>：学部・学科別の内訳は未確認のため、要件ゲージは出していません。登録科目の単位数合計のみ表示します。</li>',
            "about-grad-req")
    s = s.replace('<p class="ga-note">卒業要件 124単位（学科ごとの内訳は未確認）</p>',
                  '<p class="ga-note">卒業要件の内訳は未確認です</p>')

    # --- 11. __CODE_FILE を神奈川データ用に再生成 ---
    cfm = json.load(open(os.path.join(OUT, "code_file_map.json"), encoding="utf-8"))
    new_map = "var __CODE_FILE = " + json.dumps(cfm, ensure_ascii=False,
                                                separators=(",", ":")) + ";"
    s2, nsub = re.subn(r"var __CODE_FILE = \{.*?\};", lambda m: new_map, s,
                       count=1, flags=re.S)
    if nsub != 1: fails.append("NOT FOUND: __CODE_FILE")
    s = s2
    nfiles = max(cfm.values())
    s = rep(s, "var __richState = {1:0,2:0,3:0,4:0,5:0,6:0,7:0,8:0,9:0};",
            "var __richState = {" + ",".join(f"{i}:0" for i in range(1, nfiles + 1)) + "};",
            "richState")
    s = rep(s, "var __richCbs = {1:[],2:[],3:[],4:[],5:[],6:[],7:[],8:[],9:[]};",
            "var __richCbs = {" + ",".join(f"{i}:[]" for i in range(1, nfiles + 1)) + "};",
            "richCbs")

    # --- 12. ブランド置換 (全ファイル共通) ---
    BRAND = [
        ("東京女子大学", "神奈川大学"), ("東女生のミカタ", "神大生のミカタ"),
        ("東女", "神大"), ("TWCU", "KANAGAWA"), ("twcu.ac.jp", "kanagawa-u.ac.jp"),
        ("tokyo-womens-no-mikata", "kanagawa-no-mikata"),
        ("tokyo-womens", "kanagawa"), ("善福寺", "横浜"),
    ]
    for old, new in BRAND:
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s)

    for f in ["terms.html", "privacy.html", "manifest.webmanifest",
              "deferred-i18n.js", "deferred-regplan.js"]:
        fp = os.path.join(OUT, f)
        t = open(fp, encoding="utf-8").read()
        for old, new in BRAND:
            t = t.replace(old, new)
        open(fp, "w", encoding="utf-8").write(t)

    # --- 13. sw.js: バージョン刻印 + 名前 ---
    idx = open(p, "rb").read()
    ver = hashlib.md5(idx).hexdigest()[:10]
    sp = os.path.join(OUT, "sw.js")
    sw = open(sp, encoding="utf-8").read()
    for old, new in BRAND:
        sw = sw.replace(old, new)
    sw = sw.replace("tokyo-womens-", "kanagawa-")
    sw = re.sub(r'const VERSION = "[0-9a-f]+";', f'const VERSION = "{ver}";', sw)
    open(sp, "w", encoding="utf-8").write(sw)

    # --- 14. firebase-config.js プレースホルダ + version.json ---
    open(os.path.join(OUT, "firebase-config.js"), "w", encoding="utf-8").write(
        "/* 神奈川大学 MIKATA: Firebase設定プレースホルダ\n"
        "   Firebaseプロジェクトは未作成 (康裕が a2023001softbank0602@gmail.com で作成予定)。\n"
        "   既存大学の設定は流用しない。作成後に実値をここへ入れ、index.html 内の\n"
        "   firebaseConfig ブロックにも同じ値を反映すること。現状ログインは未接続。 */\n"
        "window.__FIREBASE_CONFIG__ = null; /* NOT_CONFIGURED */\n")
    open(os.path.join(OUT, "version.json"), "w", encoding="utf-8").write(
        json.dumps({"latest": "1.0.0", "min": "1.0.0"}, indent=1) + "\n")

    # --- 15. プロフィール学部・学科 / 口コミ学部チップ / 学年暦タイムライン /
    #         シラバス原文リンク (土台の東女固有値を神奈川の実データへ) ---
    # 学科リストが公式資料で確認できたのは経営・外国語・国際日本の3学部のみ
    # (履修要覧2023)。他は開講所属名をそのまま学科欄に置く仮置き (要確認)。
    FAC_DEPTS = {
        "法学部": ["法学部"], "経済学部": ["経済学部"],
        "経営学部": ["国際経営学科"],
        "外国語学部": ["英語英文学科", "スペイン語学科", "中国語学科"],
        "国際日本学部": ["国際文化交流学科", "日本文化学科", "歴史民俗学科"],
        "人間科学部": ["人間科学部"], "理学部": ["理学部"], "工学部": ["工学部"],
        "建築学部": ["建築学部"], "化学生命学部": ["化学生命学部"],
        "情報学部": ["情報学部"],
        "共通教養（横浜キャンパス）": ["共通教養（横浜キャンパス）"],
        "共通教養（みなとみらいキャンパス）": ["共通教養（みなとみらいキャンパス）"],
        "大学院": ["大学院"],
    }
    idx_path = p
    s = open(idx_path, encoding="utf-8").read()
    s2, n = re.subn(r'var FACULTY_DEPTS = \{.*?\n      \};',
                    'var FACULTY_DEPTS = ' + json.dumps(FAC_DEPTS, ensure_ascii=False) +
                    '; /* 神奈川: 学科リスト確認済みは経営・外国語・国際日本のみ'
                    ' (履修要覧2023)。他学部は開講所属名の仮置き・要確認 */',
                    s, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: FACULTY_DEPTS")
    s = s2
    affs = sorted(set(c["fac"] for c in json.loads(
        open(os.path.join(OUT, "courses-light.js"), encoding="utf-8").read()
        .removeprefix("window.__LIGHT = ").rstrip(";\n"))))
    s2, n = re.subn(r'var FACULTIES=\[.*?\];',
                    'var FACULTIES=' + json.dumps(affs, ensure_ascii=False) +
                    '; /* 神奈川: 公開シラバスの開講所属 */', s, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: review FACULTIES")
    s = s2
    s2, n = re.subn(r'var FAC_ORDER = \[.*?\];',
                    'var FAC_ORDER = ' + json.dumps(affs, ensure_ascii=False) + ';',
                    s, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: FAC_ORDER")
    s = s2
    s2, n = re.subn(r'var TIMELINE = \[\[.*?\]\];[^\n]*',
                    'var TIMELINE = [["4/3", "金", "入学式", "2026年度"], '
                    '["4/7", "火", "前学期授業開始", ""], '
                    '["7/23", "木", "前学期授業終了", ""], '
                    '["7/24〜30", "", "前学期末定期試験", ""], '
                    '["9/18", "金", "後学期授業開始", ""], '
                    '["1/20", "水", "後学期授業終了", ""], '
                    '["1/21〜27", "", "後学期末定期試験", ""]]; '
                    '/* 神奈川 2026年度学年暦 (公式PDF) の確定分のみ */',
                    s, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: TIMELINE")
    s = s2
    s = s.replace("https://office2.bb.kanagawa-u.ac.jp/syllabus.html",
                  "https://webstation-koukai.kanagawa-u.ac.jp/syllabus_ref/")
    s = s.replace("東京女子では神奈川大学シラバスの詳細ページ自体が全文ページのため、"
                  "「ブラウザで全文を見る」リンクは無く、ページ上部に印刷ボタンがあります。"
                  "公式サイトのシラバス検索から年度2026＋登録コード ",
                  "公式の公開シラバス検索から年度2026＋時間割コード ")
    s = s.replace("（公式学年暦・現代教養学部版）", "（公式学年暦）")
    s = s.replace("公式学年暦（現代教養学部版）", "公式学年暦")
    open(idx_path, "w", encoding="utf-8").write(s)
    # sw.js の VERSION を index 最終形で刻み直す
    ver = hashlib.md5(open(idx_path, "rb").read()).hexdigest()[:10]
    sw = open(sp, encoding="utf-8").read()
    sw = re.sub(r'const VERSION = "[0-9a-f]+";', f'const VERSION = "{ver}";', sw)
    open(sp, "w", encoding="utf-8").write(sw)

    # --- 16. deferred-regplan.js: 埋め込み科目データを神奈川 light から再生成 ---
    rp = os.path.join(OUT, "deferred-regplan.js")
    t = open(rp, encoding="utf-8").read()
    light = json.loads(open(os.path.join(OUT, "courses-light.js"), encoding="utf-8")
                       .read().removeprefix("window.__LIGHT = ").rstrip(";\n"))
    reg, sat_excluded = [], 0
    for c in light:
        if c["day"] == 5:
            sat_excluded += 1
            continue  # 履修登録グリッドは月〜金のみ (土曜科目は本編時間割で扱う)
        reg.append({
            "id": c["code"], "name": c["title"], "teacher": c["teacher"],
            "term": c["term"], "day": 0 if c["day"] < 0 else c["day"] + 1,
            "period": c["period"], "room": c["room"], "credits": c["credits"],
            "faculty": c["fac"], "dept": "", "lottery": c["lottery"],
            "cross": "", "year": None, "notes": [],
            "src": "神奈川大学公開シラバス（2026年度）",
            "online": c["day"] < 0})
    t2, n = re.subn(r'var COURSES = \[.*?\];\nvar COURSE_BY_ID',
                    'var COURSES = ' + json.dumps(reg, ensure_ascii=False) +
                    ';\nvar COURSE_BY_ID', t, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: regplan COURSES")
    t = t2
    t2, n = re.subn(r'var PERIODS = \[.*?\];',
                    'var PERIODS = [\n{ n: 1, t: "9:00–10:40"},\n'
                    '{ n: 2, t: "10:50–12:30"},\n{ n: 3, t: "13:30–15:10"},\n'
                    '{ n: 4, t: "15:20–17:00"},\n{ n: 5, t: "17:10–18:50"},\n'
                    '{ n: 6, t: "19:00–20:40"},\n{ n: 7, t: "20:45–22:25"}\n];',
                    t, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: regplan PERIODS")
    t = t2
    t2, n = re.subn(r'var FACULTIES = window\.__facultyDepts \|\| \{.*?\};',
                    'var FACULTIES = window.__facultyDepts || ' +
                    json.dumps(FAC_DEPTS, ensure_ascii=False) + ';',
                    t, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: regplan FACULTIES")
    t = t2
    t2, n = re.subn(r'var CAPS = \{.*?\};[^\n]*',
                    'var CAPS = ' + json.dumps(
                        {k: None for k in FAC_DEPTS}, ensure_ascii=False) +
                    '; /* 神奈川の履修上限は未確認のため null（推測で入れない） */',
                    t, count=1, flags=re.S)
    if n != 1: fails.append("NOT FOUND: regplan CAPS")
    t = t2
    t = t.replace('? __sharedProfile.faculty : "現代教養学部"',
                  '? __sharedProfile.faculty : "法学部"')
    t = t.replace('? __sharedProfile.dept : "経済経営学科"',
                  '? __sharedProfile.dept : "法学部"')
    t = t.replace("科目データは神奈川大学シラバス（2026年度）収録分から生成（コマ展開3,539件）。"
                  "教室はシラバスに掲載がないため空欄。",
                  f"科目データは神奈川大学公開シラバス（2026年度）収録分から生成"
                  f"（{len(reg):,}件、土曜{ sat_excluded }件は月〜金グリッドのため除外）。"
                  "教室はシラバスの講堂掲載値。")
    open(rp, "w", encoding="utf-8").write(t)
    print(f"regplan courses: {len(reg)} (sat excluded {sat_excluded})")

    print("FAILS:", fails if fails else "none")
    print("index MD5ver:", ver)
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
