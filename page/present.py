"""発表用ページ present/index.html を生成します（班員用の page/body.html から部品を取り出して4タブに並べ直す）。
計算は班員用と同じ core.js・data/ のCSVを使います。使い方: python page/present.py（gen.py の後に実行）
"""
import os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
body = open(os.path.join(HERE, 'body.html'), encoding='utf-8').read()
css = open(os.path.join(HERE, 'style.css'), encoding='utf-8').read()
gh_css = open(os.path.join(HERE, 'style_github.css'), encoding='utf-8').read()
# gen.py が SP を書き込んだ core を index.html から取り出す（班員用と完全に同じ計算にするため）
gh = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
core = gh.split('(function(){\n', 1)[1].split('  const D = {}; let failed = false;', 1)[0]


def sec(i):
    s = body.index(f'<section id="{i}"'); e = body.index('</section>', s) + len('</section>'); return body[s:e]


def inner(i):
    s = sec(i); return s[s.index('>') + 1:-len('</section>')]


def rows(i):
    """セクション内の lp-simrow（1行）を順に返す"""
    return re.findall(r'<div class="lp-simrow">.*?</div>(?=\n)', sec(i))


def with_source(html, old, new):
    assert old in html, old; return html.replace(old, new)


head = body[body.index('<header id="top">'):body.index('</header>')]
r_sel = re.search(r'<span>危険資産の期待リターン（名目・年）</span>(<select[^>]*data-sim="r".*?</select>)', head).group(1)
glide = re.search(r'<div class="lp-mode"><span>退職前後のリスク低減</span>(.*?)<span class="lp-sep"></span>', head).group(1)
kp = re.search(r'<span>子どもの口座</span>(<select[^>]*data-sim="kp".*?</select>)', head).group(1)
mode = re.search(r'(<select class="dash-select" data-modetoggle.*?</select>)', head).group(1)
kr = rows('kids-sim')       # 妻・夫の積立減額、こどもNISA開始、非課税枠の贈与、60歳からの現金、リセット
sr = rows('st-sim')         # 配当利回り、値上がり率、リセット
gx = inner('gx-sim').replace('<h2>贈与額を設定する</h2>', '')
gx = gx.replace('<div class="lp-simrow"><button type="button" class="lp-btn" data-simreset>贈与額などを初期設定に戻す</button></div>', '')

# 下振れ・家族の資産は「贈与を増やす」（＝発表の結論の条件）で表示
stress = with_source(with_source(sec('kids-stress'), 'data-source="alloc_kids" ', 'data-source="alloc_gx" '), 'data-source="alloc_kids_h" ', 'data-source="alloc_gx_h" ')
stress = stress.replace('（子どもの資産は含めていません）', '（贈与を増やした場合・子どもの資産は含めていません）')
pf_parent = inner('pf-parent')
pf_parent_cards = re.search(r'<div class="lp-cards">.*?\n    </div>', pf_parent, re.S).group(0)
pf_parent_table = re.search(r'<div class="lp-tablewrap">.*?</div>', pf_parent).group(0)
pf_parent_sub = re.search(r'<p class="lp-sub">.*?</p>', pf_parent).group(0)
pf_parent_note = re.search(r'<p class="lp-note">.*?</p>', pf_parent).group(0).replace('「退職前後のリスク低減」（ページ上部）', '「退職前後のリスク低減」（変数設定タブ）')
pf_kids = sec('pf-main').replace('ページ上部の「子どもの口座」', '変数設定タブの「子どもの口座」')
pf_kids_sub = re.search(r'<p class="lp-sub">.*?</p>', sec('pf-intro')).group(0)


def fix_refs(h):
    h = h.replace('増やさない場合（個別株ありタブ）は ', '贈与を増やさない場合は ').replace('線は「こどもNISAあり」タブ（個別株なし）と比べた', '線は個別株を買わず投資信託だけで積み立てた場合と比べた')
    return h.replace('ページ上部の「子どもの口座」', '変数設定タブの「子どもの口座」').replace('ページ上部で変更', '変数設定タブで変更').replace('（ページ上部）', '（変数設定タブ）')


pbody = f'''<div class="lp" data-read lang="ja">
  <header id="top">
    <h1 class="lp-title">ペルソナ1 ライフプランと資産運用</h1>
    <p class="lp-lead">食品メーカー勤務の妻（2026年に25歳）と1歳上の夫、29歳で長男・32歳で長女、31歳で6,000万円の住宅を購入する共働き世帯です。夫婦それぞれNISAで積み立て（25〜39歳は月5万円、40〜64歳は月10万円）、子どもにはこどもNISAと生前贈与で資産を移していきます。グラフにカーソルを合わせると数値が出ます。</p>
    <div class="lp-mode"><span>金額の表示</span>{mode}<span class="lp-note">前提の数値は「変数設定」タブで変えられます。</span></div>
    <nav class="lp-tabs" role="tablist"><button type="button" role="tab" data-tabbtn="p1" aria-selected="true">ポートフォリオと資産推移</button><button type="button" role="tab" data-tabbtn="p2" aria-selected="false">投資以外の収支</button><button type="button" role="tab" data-tabbtn="p3" aria-selected="false">Appendix</button><button type="button" role="tab" data-tabbtn="p4" aria-selected="false">変数設定</button></nav>
  </header>

  <div class="lp-tab" data-tab="p1">
  {fix_refs(sec('gx-cards'))}

  {fix_refs(sec('gx-wife'))}

  <section id="p-parent">
    <h2>親の危険資産ポートフォリオ（採用案）</h2>
    {pf_parent_sub}
    <div class="lp-pfgrid">
      <div class="lp-pfleft"><div class="lp-chart lp-pfpie" data-draw="pfpie" data-source="funds" data-set="parent" role="img" aria-label="親の危険資産ポートフォリオの配分の円グラフ"></div></div>
      <div class="lp-pfright">
    {pf_parent_cards}
    {pf_parent_table}
    {pf_parent_note}
      </div>
    </div>
  </section>

  <section id="p-kids-pf">
    <h2>子どもの危険資産ポートフォリオ（こどもNISA）</h2>
    {pf_kids_sub}
  </section>
  {pf_kids}

  {fix_refs(sec('gx-family'))}
  </div>

  <div class="lp-tab" data-tab="p2" hidden>
  <section id="p-cfview">
    <div class="lp-simrow"><b>表示する収支</b><select class="dash-select" data-cfview aria-label="表示する収支"><option value="self">毎年の収支（本人分）</option><option value="hh">世帯（夫婦合計）の収支</option></select></div>
  </section>
  {sec('cashflow').replace('<section id="cashflow">', '<section id="cashflow" data-cfpane="self">')}
  {sec('household').replace('<section id="household">', '<section id="household" data-cfpane="hh" hidden>')}
  {sec('expense')}
  </div>

  <div class="lp-tab" data-tab="p3" hidden>
  {stress}

  {fix_refs(sec('st-chart'))}
  </div>

  <div class="lp-tab" data-tab="p4" hidden>
  <section id="p-set-intro">
    <p class="lp-lead">ここで変えた値は、すべてのタブのグラフ・カードにすぐ反映されます（ページを再読み込みすると初期値に戻ります）。</p>
    <div class="lp-simrow"><button type="button" class="lp-btn" data-simreset>すべて初期設定に戻す（贈与税の表を除く）</button></div>
  </section>
  <section id="p-set-ret">
    <h2>運用の前提</h2>
    <div class="lp-simrow"><b>危険資産の期待リターン</b>{r_sel}<span>（親・名目・年。採用案の複利の目安5.9%が初期値）</span></div>
    <div class="lp-simrow"><b>退職前後のリスク低減</b>{glide}</div>
    <div class="lp-simrow"><b>子どもの口座</b>{kp}<span>（Aは「ポートフォリオと資産推移」タブの子どもの配分から計算）</span></div>
  </section>
  <section id="p-set-cash">
    <h2>積立と現金</h2>
    <p class="lp-sub">住宅購入直後の現金不足に備え、初期設定では妻31〜33歳・夫32〜34歳のNISA積立を月2万円に下げています（月5万円にすると下げません）。</p>
    {kr[0]}
    {kr[1]}
    {kr[2]}
    {kr[4]}
  </section>
  <section id="p-set-st">
    <h2>個別株（株主優待目的・月1万円）</h2>
    <p class="lp-sub">配当利回りの初期値1.5%は子どもと楽しめる優待株8銘柄の単純平均、値上がり率の初期値2%は物価並み（実質横ばい）とする保守的な仮定です。</p>
    {sr[0]}
    {sr[1]}
  </section>
  <section id="p-set-gx">
    <h2>贈与</h2>
    {kr[3]}
    {gx}
  </section>
  </div>
</div>
'''

FILES = ['annual', 'events', 'household', 'expense', 'alloc_kids', 'alloc_kids_h', 'alloc_st', 'alloc_st_h', 'alloc_gx', 'alloc_gx_h', 'alloc_base', 'jpm', 'funds']
script = f'''<script>
(function(){{
{core}
  const D = {{}}; let failed = false;
  const FILES = {FILES!r};
  const get = simGet((id) => D[id] ? {{status: 'ok', data: D[id]}} : {{status: failed ? 'error' : 'loading', data: []}});
  function renderAll(){{ Object.entries(DRAWS).forEach(([n, fn]) => document.querySelectorAll(`[data-draw="${{n}}"]`).forEach((el) => {{ if (!el.closest('[hidden]')) fn(el, get, C); }})); colorLegends(C); }}
  renderAll();
  Promise.all(FILES.map((f) => d3.csv(DATA_BASE + f + '.csv'))).then((res) => {{ FILES.forEach((f, i) => {{ D[f] = res[i]; }}); renderAll(); }}).catch(() => {{ failed = true; renderAll(); }});
  document.querySelectorAll('[data-modetoggle], [data-tgt-for]').forEach((sel) => sel.addEventListener('change', renderAll));
  // 「投資以外の収支」タブ：本人分と世帯を切り替える
  document.querySelectorAll('[data-cfview]').forEach((sel) => sel.addEventListener('change', () => {{
    document.querySelectorAll('[data-cfpane]').forEach((p) => {{ p.hidden = p.getAttribute('data-cfpane') !== sel.value; }}); renderAll(); }}));
  setupTabs(renderAll);
  setupSim(renderAll);
  setupPf(renderAll);
  setupGx(renderAll);
  let t; window.addEventListener('resize', () => {{ clearTimeout(t); t = setTimeout(renderAll, 150); }});
}})();
</script>'''


def page(data_base):
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ペルソナ1 ライフプランと資産運用</title>
<meta name="claude:search" content="共働き世帯のライフプランとNISA資産運用のシミュレーション。妻の資産の内訳、親と子どものポートフォリオの円グラフ、家族4人の資産推移、収支と支出の内訳、下振れ時の資産をグラフで示し、変数設定タブで期待リターンや贈与額を変えて再計算できます。">
<style>{gh_css}{css}
.lp-pieleg{{justify-content:center;margin-top:var(--cds-gap-sm)}}
.lp-chart.lp-pfpie{{flex-wrap:wrap}}</style>
</head>
<body>
<div class="wrap">
{pbody}
<p class="lp-foot">試算：J.P.モルガン・アセット・マネジメント「2027年 長期資産市場予想（円ベース）」、LSEGリッパー資料（2026年3月時点）、各社公表資料をもとに作成。</p>
</div>
<script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<script>const DATA_BASE = {json.dumps(data_base)};</script>
{script}
</body>
</html>
'''


os.makedirs(os.path.join(ROOT, 'present'), exist_ok=True)
open(os.path.join(ROOT, 'present', 'index.html'), 'w', encoding='utf-8').write(page('../data/'))
print('present/index.html を生成しました')
if __name__ == '__main__' and os.environ.get('ART_DIR'):
    d = os.environ['ART_DIR']; os.makedirs(os.path.join(d, 'data'), exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page('data/'))
    import shutil
    for f in FILES: shutil.copy(os.path.join(ROOT, 'data', f + '.csv'), os.path.join(d, 'data', f + '.csv'))
    print('artifact用:', d)
