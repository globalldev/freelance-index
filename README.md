# Индекс фриланса freelance.tg - weekly freelance index

Сколько заказов для фрилансеров публикуют за неделю и какой у них бюджет - по ленте [freelance.tg](https://freelance.tg).
Русскоязычные площадки и зарубежные биржи посчитаны отдельно.

- Данные - [freelance-index.csv](freelance-index.csv), новая неделя добавляется по понедельникам, в среду уточняется
- Выводы и методика - https://freelance.tg/zakazy/indeks/
- Лицензия CC BY 4.0 - используйте со ссылкой на https://freelance.tg/zakazy/indeks/

## Колонки

| Колонка | Что в ней |
|---|---|
| week_from, week_to | неделя с понедельника по воскресенье, по Москве |
| market | ru - русскоязычные площадки, intl - зарубежные |
| dataset | total - все заказы, section - раздел, source - площадка |
| name | раздел или площадка |
| orders | заказов за неделю |
| change_pct | изменение к прошлой неделе в процентах, пусто - сравнивать не с чем |
| with_price | заказов с указанной ценой |
| p25_rub, median_rub, p75_rub | бюджет в рублях: четверть заказов дешевле p25, половина дешевле медианы, три четверти дешевле p75 |

## English

Weekly number of freelance orders and their budgets, computed from the freelance.tg feed.
Russian-language platforms (`ru`) and international marketplaces (`intl`) are counted separately.
Data is in [freelance-index.csv](freelance-index.csv), updated every Monday and completed on Wednesday.
Online page with a chart: https://globalldev.github.io/freelance-index/
License CC BY 4.0, cite as: freelance.tg, "Freelance index", https://freelance.tg/zakazy/indeks/
