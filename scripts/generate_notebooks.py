"""Create docs/{en,hy,ru}/examples.ipynb: shared code, texts in three languages. Run `make notebook` afterwards."""

from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
# Texts of the sections, then the words inside the charts: `<<word>>` in the code is replaced by the text of the language.
TEXT = {
    "en": {
        "title": "# Armenia in international rankings: examples\n\nAll queries run against `data/arm_rankings.duckdb` in read-only mode. See [database](database.md), "
                 "[data quality](data_quality.md) and the [data dictionary](../data_dictionary.md).",
        "sources": "## Sources\n\n`v_sources` lists every edition of every document with its address and checksum.",
        "today": "## Where does Armenia stand?\n\n`v_armenia` has all years of all rankings, `is_last_year` keeps the last ones. Read the place together with "
                 "the number of countries. `rank_source = 'computed'` marks places counted by this project: the publisher gives only scores.",
        "position": "The lists have from 100 to 215 countries, so places cannot be compared directly. The share of the list that stands below Armenia can.",
        "history": "## How has the place changed?\n\nOnly years whose list is at least 90 % as long as the last one (`is_rank_comparable`). Missing years break the line. "
                   "A place also moves when other countries change.",
        "governance": "## Is the change real?\n\nThe governance indicators have margins of 90 %. When the margins of two years overlap, the difference is not reliable: "
                      "since 2012 only control of corruption and voice and accountability have clearly changed.",
        "comparison": "## Armenia and seven other countries\n\nThe Corruption Perceptions Index, each country next to Armenia. A higher score means less perceived corruption.",
        "neighbours": "## Who stands next to Armenia?\n\nThree places above and three below in the last edition of the Global Innovation Index.",
        "innovation": "## Inputs and outputs of innovation\n\nThe same index in two halves: the conditions for innovation and its results. "
                      "WIPO changes the set of indicators every year, so small moves say little.",
        "bready": "## Business environment by topic\n\nBusiness Ready has one edition of 100 economies. The places are computed here.",
        "quality": "## Quality checks\n\n`WARN` marks a property of the source, explained in [data quality](data_quality.md).",
        "lineage": "## From a value to the source\n\nEvery value keeps its file and the cell, line or record it was read from.",
        "below": "Share of the list below Armenia, %", "of": "of", "place": "Place, first at the top", "score": "Score, 0–100",
        "margins": "Score from 0 to 100 with its 90 % margin", "armenia": "Armenia", "other": "country in the title",
    },
    "hy": {
        "title": "# Հայաստանը միջազգային վարկանիշներում․ օրինակներ\n\nԲոլոր հարցումները կատարվում են `data/arm_rankings.duckdb` բազայի նկատմամբ՝ միայն ընթերցման ռեժիմով։ "
                 "Տե՛ս [տվյալների բազա](database.md), [տվյալների որակ](data_quality.md) և [տվյալների բառարան](../data_dictionary.md)։",
        "sources": "## Աղբյուրներ\n\n`v_sources`-ը ներկայացնում է յուրաքանչյուր փաստաթղթի բոլոր խմբագրությունները՝ հասցեով և ստուգիչ գումարով։",
        "today": "## Ո՞ր տեղում է Հայաստանը\n\n`v_armenia`-ում բոլոր վարկանիշների բոլոր տարիներն են, `is_last_year`-ը թողնում է վերջինները։ Տեղը կարդացեք երկրների թվի հետ։ "
                 "`rank_source = 'computed'` նշումն ունեն այն տեղերը, որոնք հաշվարկել է այս նախագիծը․ հրատարակիչը տալիս է միայն միավորներ։",
        "position": "Ցանկերում 100-ից 215 երկիր կա, ուստի տեղերն ուղղակի համեմատել չի կարելի։ Կարելի է համեմատել ցանկի այն մասնաբաժինը, որը Հայաստանից ցածր է։",
        "history": "## Ինչպե՞ս է փոխվել տեղը\n\nՄիայն այն տարիները, երբ ցանկի երկարությունը վերջինի առնվազն 90 %-ն էր (`is_rank_comparable`)։ Բացակայող տարիներն ընդհատում են գիծը։ "
                   "Տեղը փոխվում է նաև այն ժամանակ, երբ փոխվում են այլ երկրներ։",
        "governance": "## Փոփոխությունն իրակա՞ն է\n\nԿառավարման ցուցանիշներն ունեն 90 % վստահության սահմաններ։ Երբ երկու տարվա սահմանները հատվում են, տարբերությունը վստահելի չէ․ "
                      "2012 թվականից հստակ փոխվել են միայն կոռուպցիայի վերահսկումը և ձայնի իրավունքն ու հաշվետվողականությունը։",
        "comparison": "## Հայաստանը և յոթ այլ երկիր\n\nԿոռուպցիայի ընկալման ինդեքսը՝ յուրաքանչյուր երկիր Հայաստանի կողքին։ Բարձր միավորը նշանակում է ավելի քիչ ընկալվող կոռուպցիա։",
        "neighbours": "## Ո՞վ է Հայաստանի կողքին\n\nԵրեք տեղ վերև և երեք տեղ ներքև Գլոբալ ինովացիոն ինդեքսի վերջին թողարկման մեջ։",
        "innovation": "## Նորարարության պայմաններն ու արդյունքները\n\nՆույն ինդեքսը երկու մասով՝ նորարարության պայմանները և դրա արդյունքները։ "
                      "ՄՍՀԿ-ն ամեն տարի փոխում է ցուցանիշների կազմը, ուստի փոքր տեղաշարժերը քիչ բան են ասում։",
        "bready": "## Գործարար միջավայրն ըստ թեմաների\n\nBusiness Ready-ն ունի մեկ թողարկում՝ 100 տնտեսությամբ։ Տեղերը հաշվարկված են այստեղ։",
        "quality": "## Որակի ստուգումներ\n\n`WARN`-ը նշում է աղբյուրի առանձնահատկություն, որը բացատրված է [տվյալների որակ](data_quality.md) բաժնում։",
        "lineage": "## Արժեքից մինչև աղբյուր\n\nՅուրաքանչյուր արժեք պահում է իր ֆայլը և այն բջիջը, տողը կամ գրառումը, որտեղից կարդացվել է։",
        "below": "Հայաստանից ցածր գտնվող մասնաբաժինը ցանկում, %", "of": "/", "place": "Տեղ, առաջինը վերևում է", "score": "Միավոր, 0–100",
        "margins": "Միավոր 0-ից 100՝ 90 % սահմաններով", "armenia": "Հայաստան", "other": "վերնագրում նշված երկիրը",
    },
    "ru": {
        "title": "# Армения в международных рейтингах: примеры\n\nВсе запросы выполняются к `data/arm_rankings.duckdb` в режиме только чтения. См. [описание базы](database.md), "
                 "[качество данных](data_quality.md) и [словарь данных](../data_dictionary.md).",
        "sources": "## Источники\n\n`v_sources` перечисляет все редакции каждого документа с адресом и контрольной суммой.",
        "today": "## На каком месте Армения?\n\nВ `v_armenia` все годы всех рейтингов, `is_last_year` оставляет последние. Читайте место вместе с числом стран. "
                 "`rank_source = 'computed'` стоит у мест, которые посчитал этот проект: издатель даёт только баллы.",
        "position": "В списках от 100 до 215 стран, поэтому сами места сравнивать нельзя. Можно сравнить долю списка, которая стоит ниже Армении.",
        "history": "## Как менялось место?\n\nТолько годы, когда список был не короче 90 % последнего (`is_rank_comparable`). Пропущенные годы разрывают линию. "
                   "Место меняется и тогда, когда меняются другие страны.",
        "governance": "## Есть ли изменение на самом деле?\n\nУ показателей управления есть границы с доверием 90 %. Если границы двух лет пересекаются, разница ненадёжна: "
                      "с 2012 года заметно изменились только контроль коррупции и право голоса и подотчётность.",
        "comparison": "## Армения и семь других стран\n\nИндекс восприятия коррупции, каждая страна рядом с Арменией. Чем выше балл, тем меньше коррупции видят опрошенные.",
        "neighbours": "## Кто рядом с Арменией?\n\nТри места выше и три ниже в последнем выпуске Глобального инновационного индекса.",
        "innovation": "## Условия для инноваций и их результаты\n\nТот же индекс по половинам: условия для инноваций и то, что из них получилось. "
                      "ВОИС каждый год меняет набор показателей, поэтому небольшие сдвиги мало о чём говорят.",
        "bready": "## Деловая среда по темам\n\nУ Business Ready один выпуск, в нём 100 экономик. Места посчитаны здесь.",
        "quality": "## Проверки качества\n\n`WARN` отмечает особенность источника, она объяснена в разделе [качество данных](data_quality.md).",
        "lineage": "## От значения к источнику\n\nКаждое значение хранит свой файл и ячейку, строку или запись, откуда оно прочитано.",
        "below": "Доля списка ниже Армении, %", "of": "из", "place": "Место, первое наверху", "score": "Балл, 0–100",
        "margins": "Балл от 0 до 100 с границами 90 %", "armenia": "Армения", "other": "страна из заголовка",
    },
}
SETUP = """\
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

DATABASE = next(path for path in (Path("data/arm_rankings.duckdb"), Path("../../data/arm_rankings.duckdb")) if path.exists())
con = duckdb.connect(str(DATABASE), read_only=True)
BLUE, ORANGE, AQUA, GREY, INK, MUTED = "#257de0", "#f47230", "#00b894", "#8c8c8c", "#191919", "#666666"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#cccccc", "axes.labelcolor": MUTED, "axes.titlesize": 10,
                     "axes.titlelocation": "left", "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED, "grid.color": "#ececec",
                     "axes.axisbelow": True, "lines.linewidth": 2, "legend.frameon": False})


def query(sql, parameters=None):
    return con.execute(sql, parameters or []).df()


def by_year(table, column):
    \"\"\"One value for each year; missing years stay empty and break the line.\"\"\"
    values = table.set_index("data_year")[column].astype(float)
    return values.reindex(range(values.index.min(), values.index.max() + 1))"""
SOURCES = "query('SELECT ranking_code, title_{lang}, ext, released, n_observations, edition_no FROM v_sources ORDER BY 1, 6')"
TODAY = """\
today = query('''
    SELECT ranking_{lang} AS ranking, indicator_{lang} AS indicator, data_year, round(score, 3) AS score, rank, n_countries, rank_source, rank_percent
    FROM v_armenia WHERE is_last_year ORDER BY rank_percent
''')
today"""
POSITION = """\
part = today.dropna(subset="rank_percent").sort_values("rank_percent", ascending=False)
fig, ax = plt.subplots(figsize=(9, 10))
bars = ax.barh(part["indicator"], 100 - part["rank_percent"], height=0.6, color=BLUE)
ax.bar_label(bars, [f"{rank:.0f} <<of>> {n}, {year}" for rank, n, year in zip(part["rank"], part["n_countries"], part["data_year"])], padding=4, fontsize=8, color=MUTED)
ax.set(xlabel="<<below>>", xlim=(0, 115), xticks=range(0, 101, 25))
ax.margins(y=0.01)
ax.grid(axis="x")
ax.tick_params(length=0)
fig.tight_layout()
plt.show()"""
HISTORY = """\
history = query('''
    SELECT indicator_code, indicator_{lang} AS indicator, data_year, rank, n_countries
    FROM v_armenia WHERE indicator_code IN ('hdi', 'cpi', 'gii', 'whr') AND is_rank_comparable ORDER BY data_year
''')
fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey=True)
for ax, code in zip(axes.flat, ("hdi", "cpi", "gii", "whr")):
    part = history[history["indicator_code"] == code]
    line, last = by_year(part, "rank"), part.iloc[-1]
    ax.plot(line.index, line, color=BLUE, marker="o", markersize=4)
    ax.set_title(f"{last['indicator']}: {last['rank']} <<of>> {last['n_countries']}, {last['data_year']}")
    ax.grid(axis="y")
    ax.tick_params(length=0)
axes[0, 0].set_ylim(135, 1)
axes[0, 0].xaxis.set_major_locator(MaxNLocator(integer=True))
fig.supylabel("<<place>>", fontsize=9, color=MUTED)
fig.tight_layout()
plt.show()"""
GOVERNANCE = """\
governance = query('''
    SELECT n.indicator_{lang} AS indicator, o.score AS old, o.score_lower AS old_lower, o.score_upper AS old_upper,
           n.score AS new, n.score_lower AS new_lower, n.score_upper AS new_upper,
           n.score_lower > o.score_upper OR n.score_upper < o.score_lower AS is_reliable_change
    FROM v_armenia o JOIN v_armenia n USING (indicator_code)
    WHERE o.ranking_code = 'wgi' AND o.data_year = 2012 AND n.is_last_year ORDER BY n.score
''')
fig, ax = plt.subplots(figsize=(9, 4))
for shift, name, color, label in ((0.14, "old", GREY, "2012"), (-0.14, "new", BLUE, "2025")):
    margins = [governance[name] - governance[f"{name}_lower"], governance[f"{name}_upper"] - governance[name]]
    ax.errorbar(governance[name], governance.index + shift, xerr=margins, fmt="o", markersize=8, color=color, label=label)
ax.set_yticks(governance.index, governance["indicator"])
ax.set(xlabel="<<margins>>", xlim=(20, 80))
ax.grid(axis="x")
ax.tick_params(length=0)
ax.legend(ncols=2, loc="lower right", bbox_to_anchor=(1, 1))
fig.tight_layout()
plt.show()
governance[["indicator", "old", "new", "is_reliable_change"]].round(1)"""
COMPARISON = """\
scores = query('''
    SELECT country_code, country_{lang} AS country, data_year, score
    FROM v_observation_latest WHERE indicator_code = 'cpi' AND is_comparison ORDER BY data_year
''')
armenia = by_year(scores[scores["country_code"] == "ARM"], "score")
others = scores[(scores["country_code"] != "ARM") & (scores["data_year"] == scores["data_year"].max())].sort_values("score", ascending=False)
fig, axes = plt.subplots(2, 4, figsize=(10, 5), sharex=True, sharey=True)
for ax, code, country in zip(axes.flat, others["country_code"], others["country"]):
    line = by_year(scores[scores["country_code"] == code], "score")
    ax.plot(armenia.index, armenia, color=BLUE, label="<<armenia>>")
    ax.plot(line.index, line, color=ORANGE, label="<<other>>")
    for values in (armenia, line):
        higher = values.iloc[-1] >= max(armenia.iloc[-1], line.iloc[-1])
        ax.annotate(f"{values.iloc[-1]:.0f}", (values.index[-1], values.iloc[-1]), xytext=(5, 1 if higher else -8), textcoords="offset points", fontsize=9)
    ax.set_title(country)
    ax.grid(axis="y")
    ax.tick_params(length=0)
axes[0, 0].set(xlim=(2011, 2029), ylim=(0, 100), xticks=(2012, 2018, 2025))
axes[0, 3].tick_params(labelbottom=True)
axes[1, 3].axis("off")
axes[1, 3].legend(*axes[0, 0].get_legend_handles_labels(), loc="center")
fig.supylabel("<<score>>", fontsize=9, color=MUTED)
fig.tight_layout()
plt.show()"""
NEIGHBOURS = """\
query('''
    SELECT o.rank, o.country_{lang} AS country, round(o.score, 1) AS score, o.rank_lower, o.rank_upper
    FROM v_observation_latest o JOIN v_armenia a USING (indicator_code, data_year)
    WHERE a.indicator_code = 'gii' AND a.is_last_year AND abs(o.rank - a.rank) <= 3 ORDER BY o.rank
''')"""
INNOVATION = """\
innovation = query('''
    SELECT indicator_code, indicator_{lang} AS indicator, data_year, rank FROM v_armenia WHERE ranking_code = 'gii' ORDER BY data_year
''')
fig, ax = plt.subplots(figsize=(9, 4))
for code, color in (("gii", BLUE), ("gii_inputs", ORANGE), ("gii_outputs", AQUA)):
    part = innovation[innovation["indicator_code"] == code]
    ax.plot(part["data_year"], part["rank"], color=color, marker="o", markersize=5, label=part["indicator"].iloc[0])
    ax.annotate(f"{part['rank'].iloc[-1]}", (part["data_year"].iloc[-1], part["rank"].iloc[-1]), xytext=(9, 0), textcoords="offset points", va="center", fontsize=9)
ax.set(ylabel="<<place>>", ylim=(95, 35), xticks=innovation["data_year"].unique())
ax.grid(axis="y")
ax.tick_params(length=0)
ax.legend(ncols=3, loc="lower left", bbox_to_anchor=(0, 1), fontsize=9)
fig.tight_layout()
plt.show()"""
BREADY = """\
topics = query('''
    SELECT indicator_{lang} AS indicator, score, rank, n_countries FROM v_armenia WHERE ranking_code = 'bready' AND is_last_year ORDER BY score
''')
fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.barh(topics["indicator"], topics["score"], height=0.6, color=BLUE)
ax.bar_label(bars, [f"{score:.0f} ({rank} <<of>> {n})" for score, rank, n in zip(topics["score"], topics["rank"], topics["n_countries"])], padding=4, fontsize=8, color=MUTED)
ax.set(xlabel="<<score>>", xlim=(0, 115), xticks=range(0, 101, 25))
ax.grid(axis="x")
ax.tick_params(length=0)
fig.tight_layout()
plt.show()"""
QUALITY = "query('SELECT check_name, status, details FROM qc_summary ORDER BY status DESC, check_name')"
LINEAGE = """\
query('''
    SELECT indicator_{lang}, data_year, score, rank_published, rank_computed, source_ref, file_id, source_url
    FROM v_observation_latest WHERE country_code = 'ARM' AND data_year = 2025 AND indicator_code IN ('hdi', 'cpi', 'whr', 'wgi_cc') ORDER BY 1
''')"""
SECTIONS = (("sources", SOURCES), ("today", TODAY), ("position", POSITION), ("history", HISTORY), ("governance", GOVERNANCE), ("comparison", COMPARISON),
            ("neighbours", NEIGHBOURS), ("innovation", INNOVATION), ("bready", BREADY), ("quality", QUALITY), ("lineage", LINEAGE))


def build_notebook(lang: str):
    text = TEXT[lang]
    cells = [nbformat.v4.new_markdown_cell(text["title"]), nbformat.v4.new_code_cell(SETUP)]
    for section, code in SECTIONS:
        code = code.replace("{lang}", lang)
        for word in ("below", "of", "place", "score", "margins", "armenia", "other"):
            code = code.replace(f"<<{word}>>", text[word])
        cells += [nbformat.v4.new_markdown_cell(text[section]), nbformat.v4.new_code_cell(code)]
    cells.append(nbformat.v4.new_code_cell("con.close()"))
    for number, cell in enumerate(cells):
        cell["id"] = f"cell-{number:02d}"  # stable ids keep the git diff readable
    notebook = nbformat.v4.new_notebook(cells=cells)
    notebook.metadata["language_info"] = {"name": "python"}
    return notebook


if __name__ == "__main__":
    for language in TEXT:
        path = ROOT / "docs" / language / "examples.ipynb"
        nbformat.write(build_notebook(language), path)
        print(path)
