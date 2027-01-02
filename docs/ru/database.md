# База данных

[English](../en/database.md) | [Հայերեն](../hy/database.md) | **Русский**

## Слои

| Слой | Таблицы | Содержание |
|---|---|---|
| Источники | `meta_document`, `meta_file`, `meta_document_file`, `meta_parse`, `skipped_value` | документы, файлы и их редакции, что прочитано и что пропущено |
| Измерения | `dim_ranking`, `dim_indicator`, `dim_country`, `country_alias` | названия на трёх языках, шкалы, лицензии, названия стран в источниках |
| Данные | `observation` | баллы и места всех стран |
| Служебные | `translation`, `qc_summary`, `meta_language` | память переводов, проверки качества, языки |
| Представления | `v_armenia`, `v_observation_latest`, `v_observation`, `v_sources`, `v_translation_required` | с чем работать |

Все столбцы описаны в [словаре данных](../data_dictionary.md).

## Строка и идентификаторы

Строка `observation` – одна страна за один год по одному показателю из одного файла; `source_ref` называет ячейку, строку или запись, откуда она прочитана. `v_observation_latest` берёт каждый год показателя целиком из одного выпуска, поэтому места двух выпусков никогда не стоят рядом.

Коды стран – ISO 3166-1 alpha-3. У Косово код `XKX`, у Нормандских островов, которые Всемирный банк даёт одной строкой, `CHI`. У территорий без кода, которые часть рейтингов считает отдельно, коды этого проекта: `X_NORTHERN_CYPRUS`, `X_SOMALILAND`, `X_ZANZIBAR`, `X_WEST_BANK`, `X_GAZA`. Название не выражает позиции о статусе территории.

## Год данных и год выпуска

`data_year` – год, который источник ставит у значения. `edition_year` – год доклада, где оно напечатано: Всемирный доклад о счастье 2026 года описывает три года, которые кончаются 2025-м, а «Свобода в мире» 2026 года описывает 2025-й. `dim_indicator.break_year` – первый год нынешней методики, если издатель предупреждает, что более ранние годы несравнимы. `dim_ranking.series_kind` говорит, как читать прошлые годы:

- `editions`: каждый год такой, каким напечатан в своём выпуске (коррупция, инновации, счастье, логистика, B-READY, электронное правительство, открытость бюджета, свобода в мире, свобода прессы, экология);
- `revised`: издатель пересчитывает весь ряд в каждом выпуске (человеческое развитие, управление, демократия, статистика, устойчивое развитие, туризм, ВВП и другие показатели Всемирного банка, человеческий капитал, гендерное неравенство, продолжительность жизни, риск). `edition_year` пуст, а места прошлых лет отличаются от мест в старых докладах.

## Баллы и суммы

`score` – точка на шкале показателя, от `scale_min` до `scale_max`. У показателя, который не является баллом, есть единица `unit`: `usd`, `intl_usd`, `years`, `percent` или `ug_m3`, а конец шкалы пуст там, где предела нет. У балла `unit` равен `NULL`.

Обычно чем выше значение, тем лучше. Где `lower_is_better` истинно, на первом месте самое низкое значение: гендерное неравенство, платежи за здоровье из своего кармана, PM2.5 и риск.

## Места

`rank_published` – место от издателя. `rank_computed` посчитано здесь по опубликованным баллам всех стран и территорий файла; при равных баллах у стран одно, лучшее место. В представлениях `rank` – первое из них, если оно есть, иначе второе, а `rank_source` говорит, какое. Если `dim_ranking.computes_place` ложно, второе не используется, и `rank` может быть пустым; у «Свободы в мире» вместо места есть группа в `category`. `rank_lower` и `rank_upper` – границы места, `score_lower` и `score_upper` – границы балла, все как опубликовано; `dim_indicator.margin_level` – их уровень доверия, если источник его называет.

`v_armenia.is_rank_comparable` ложно, когда список того года был короче последнего больше чем на 10 % или длиннее больше чем на 25 %: балл сравнивать можно, место нельзя.

## Языки

`*_en`, `*_hy` и `*_ru` – названия на трёх языках. Большинство названий стран взято из CLDR (`translation.method = 'cldr-47'`), остальные тексты написал ИИ-агент (`assistant`); `reviewed` истинно только после проверки человеком.

## Примеры

Армения и соседи в последнем выпуске индекса восприятия коррупции:

```sql
SELECT country_ru, score, score_lower, score_upper, rank, n_countries
FROM v_observation_latest
WHERE indicator_code = 'cpi' AND is_comparison AND data_year = 2025
ORDER BY rank;
```

Какие показатели управления действительно изменились с 2012 года? Только те, у которых границы не пересекаются:

```sql
SELECT n.indicator_ru, round(o.score, 1) AS score_2012, round(n.score, 1) AS score_2025,
       n.score_lower > o.score_upper OR n.score_upper < o.score_lower AS is_reliable_change
FROM v_armenia o JOIN v_armenia n USING (indicator_code)
WHERE o.ranking_code = 'wgi' AND o.data_year = 2012 AND n.data_year = 2025
ORDER BY 4 DESC, 1;
```

Места по человеческому развитию за годы, когда список был достаточно длинным:

```sql
SELECT data_year, score, rank, n_countries
FROM v_armenia
WHERE indicator_code = 'hdi' AND is_rank_comparable
ORDER BY data_year;
```

Кто стоит рядом с Арменией в последнем выпуске Глобального инновационного индекса?

```sql
SELECT o.rank, o.country_ru, round(o.score, 1) AS score
FROM v_observation_latest o JOIN v_armenia a USING (indicator_code, data_year)
WHERE a.indicator_code = 'gii' AND a.is_last_year AND abs(o.rank - a.rank) <= 3
ORDER BY o.rank;
```
