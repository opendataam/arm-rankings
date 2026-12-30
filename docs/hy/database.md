# Տվյալների բազա

[English](../en/database.md) | **Հայերեն** | [Русский](../ru/database.md)

## Շերտեր

| Շերտ | Աղյուսակներ | Բովանդակություն |
|---|---|---|
| Աղբյուրներ | `meta_document`, `meta_file`, `meta_document_file`, `meta_parse`, `skipped_value` | փաստաթղթեր, ֆայլեր և դրանց խմբագրությունները, ինչ է կարդացվել և ինչ է բաց թողնվել |
| Չափումներ | `dim_ranking`, `dim_indicator`, `dim_country`, `country_alias` | անվանումներ երեք լեզվով, սանդղակներ, լիցենզիաներ, երկրների անվանումներն աղբյուրներում |
| Տվյալներ | `observation` | բոլոր երկրների միավորներն ու տեղերը |
| Ծառայողական | `translation`, `qc_summary`, `meta_language` | թարգմանությունների հիշողություն, որակի ստուգումներ, լեզուներ |
| Տեսքեր | `v_armenia`, `v_observation_latest`, `v_observation`, `v_sources`, `v_translation_required` | ինչի հետ աշխատել |

Բոլոր սյունակները նկարագրված են [տվյալների բառարանում](../data_dictionary.md)։

## Տող և նույնացուցիչներ

`observation`-ի մեկ տողը մեկ երկիր է մեկ տարում՝ մեկ ցուցանիշով, մեկ ֆայլից․ `source_ref`-ը նշում է այն բջիջը, տողը կամ գրառումը, որտեղից կարդացվել է։ `v_observation_latest`-ը ցուցանիշի յուրաքանչյուր տարին ամբողջությամբ վերցնում է մեկ թողարկումից, ուստի երկու թողարկման տեղերը երբեք կողք կողքի չեն հայտնվում։

Երկրների կոդերը ISO 3166-1 alpha-3 են։ Կոսովոյի կոդը `XKX` է։ Առանց կոդի տարածքները, որոնք որոշ վարկանիշներ առանձին են հաշվում, ունեն այս նախագծի կոդերը՝ `X_NORTHERN_CYPRUS`, `X_SOMALILAND`, `X_ZANZIBAR`, `X_WEST_BANK`, `X_GAZA`։ Անվանումը դիրքորոշում չէ տարածքի կարգավիճակի մասին։

## Տվյալների տարի և թողարկման տարի

`data_year`-ը այն տարին է, որը աղբյուրը նշում է արժեքի մոտ։ `edition_year`-ը այն զեկույցի տարին է, որտեղ արժեքը տպագրվել է․ 2026 թվականի Երջանկության համաշխարհային զեկույցը նկարագրում է 2025-ով ավարտվող երեք տարին։ `dim_ranking.series_kind`-ը հուշում է, թե ինչպես կարդալ անցած տարիները․

- `editions`․ յուրաքանչյուր տարին այնպիսին է, ինչպես տպագրվել է իր թողարկման մեջ (կոռուպցիա, նորարարություն, երջանկություն, լոգիստիկա, B-READY),
- `revised`․ հրատարակիչը յուրաքանչյուր թողարկման մեջ վերահաշվարկում է ամբողջ շարքը (մարդկային զարգացում, կառավարում, ժողովրդավարություն, վիճակագրություն)։ `edition_year`-ը դատարկ է, իսկ անցած տարիների տեղերը տարբերվում են հին զեկույցների տեղերից։

## Տեղեր

`rank_published`-ը հրատարակչի տված տեղն է։ `rank_computed`-ը հաշվարկված է այստեղ՝ ֆայլի բոլոր երկրների և տարածքների հրապարակված միավորներով․ հավասար միավորների դեպքում երկրներն ունեն նույն՝ լավագույն տեղը։ Տեսքերում `rank`-ը առաջինն է, եթե այն կա, այլապես՝ երկրորդը, իսկ `rank_source`-ը ցույց է տալիս, թե որն է։ `rank_lower`-ը և `rank_upper`-ը տեղի սահմաններն են, `score_lower`-ը և `score_upper`-ը՝ միավորի, բոլորը՝ ինչպես հրապարակված են․ `dim_indicator.margin_level`-ը դրանց վստահության մակարդակն է, եթե աղբյուրը նշում է այն։

`v_armenia.is_rank_comparable`-ը կեղծ է, երբ այդ տարվա ցանկը վերջինից կարճ էր ավելի քան 10 %-ով․ միավորը կարելի է համեմատել, տեղը՝ ոչ։

## Լեզուներ

`*_en`, `*_hy` և `*_ru` դաշտերը երեք լեզվով անվանումներն են։ Երկրների անվանումների մեծ մասը վերցված է CLDR-ից (`translation.method = 'cldr-47'`), մյուս տեքստերը գրել է ԱԲ գործակալը (`assistant`)․ `reviewed`-ը ճշմարիտ է միայն մարդու ստուգումից հետո։

## Օրինակներ

Հայաստանը և հարևանները Կոռուպցիայի ընկալման ինդեքսի վերջին թողարկման մեջ․

```sql
SELECT country_hy, score, score_lower, score_upper, rank, n_countries
FROM v_observation_latest
WHERE indicator_code = 'cpi' AND is_comparison AND data_year = 2025
ORDER BY rank;
```

Կառավարման ո՞ր ցուցանիշներն են իսկապես փոխվել 2012 թվականից։ Միայն նրանք, որոնց սահմանները չեն հատվում․

```sql
SELECT n.indicator_hy, round(o.score, 1) AS score_2012, round(n.score, 1) AS score_2025,
       n.score_lower > o.score_upper OR n.score_upper < o.score_lower AS is_reliable_change
FROM v_armenia o JOIN v_armenia n USING (indicator_code)
WHERE o.ranking_code = 'wgi' AND o.data_year = 2012 AND n.data_year = 2025
ORDER BY 4 DESC, 1;
```

Մարդկային զարգացման տեղերն այն տարիներին, երբ ցանկը բավականաչափ երկար էր․

```sql
SELECT data_year, score, rank, n_countries
FROM v_armenia
WHERE indicator_code = 'hdi' AND is_rank_comparable
ORDER BY data_year;
```

Ո՞վ է Հայաստանի կողքին Գլոբալ ինովացիոն ինդեքսի վերջին թողարկման մեջ։

```sql
SELECT o.rank, o.country_hy, round(o.score, 1) AS score
FROM v_observation_latest o JOIN v_armenia a USING (indicator_code, data_year)
WHERE a.indicator_code = 'gii' AND a.is_last_year AND abs(o.rank - a.rank) <= 3
ORDER BY o.rank;
```
