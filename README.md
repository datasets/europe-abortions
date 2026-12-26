Romania reported nearly a million legal abortions in 1990, the year after it repealed its restrictions, and about 30,000 in 2024. This dataset gives the legal abortions reported by 33 European countries, from 1960 at the earliest, with rates per 1,000 women and the age of the woman.

Updated annually. The latest figures are for 2024.

The figures leave out abortions done abroad, unreported ones and illegal ones. So a low figure in a country with a strict law doesn't mean that few women there had an abortion.

## What stands out

- **Romania reported 177 abortions per 1,000 women in 1990.** The next highest rate for any other country here is Estonia's 119, in 1965. Romania's own number that year was 1.1 million, but there is no population figure to work out a rate. [A decree restricted abortion in 1966](https://link.springer.com/article/10.1186/1742-4755-8-39) and was repealed in December 1989. That year Romania reported 190,000.
- **France has the highest rate among the 23 countries here with a figure since 2020.** It was 17 per 1,000 women in 2024, up from 15 in 2016. England and Wales, not in this data, is higher: about 24 per 1,000 women aged 15 to 44 in 2024. Bulgaria (in 2021) and Georgia come next, at 15 and 14.
- **Poland reported about 138,000 in 1980 and fewer than 900 in 2024.** The number was already down to 12,000 in 1992, before [a law of January 1993](https://api.sejm.gov.pl/eli/acts/DU/1993/78/text.html) restricted abortion. It was 1,100 in 2019. [A court ruling of October 2020](https://api.sejm.gov.pl/eli/acts/DU/2021/175/text.html), in force from January 2021, removed one of the legal grounds. The next figure, for 2022, is 160.
- **The Baltic rates are far below those of the early 1990s.** Estonia went from 77 per 1,000 women in 1990 to 11 in 2024, and Lithuania from 53 to 4.

## Data

### data/abortions.csv

One row per country and year: the number of abortions, women aged 15 to 49, and three rates.

- `abortions_per_1000_women_15_49` is worked out by DataHub from Eurostat's population table.
- `eurostat_rate_per_1000_women_10_54` is Eurostat's own rate. It starts in 2013 and counts a wider age range, so it is lower.
- `eurostat_ratio_per_1000_live_births` compares abortions with births, also from 2013.

### data/abortions-by-age.csv

One row per country, year and age group of the woman, where the country reports it.

## Caveats

- **Countries don't all report in the same way.** Eurostat depends on what each one sends, and laws and definitions differ. Some figures are partial or rounded. Italy has the same figure for 1999 and 2000, so one is probably a repeat.
- **Ten countries have no figure since 2020.** The last ones are for Iceland (2018), Montenegro (2017), Denmark (2014), Belgium (2011), Sweden (2010), Norway (2006), Greece (2003), the Netherlands (1997), North Macedonia (1996) and Austria (1988). Ireland, Cyprus, Luxembourg, Malta, Liechtenstein, Türkiye and Bosnia and Herzegovina have none at all.
- **Series start in different years and many have gaps.** Only 12 begin in 1960. Moldova, Serbia, Switzerland, Georgia and Ukraine begin in 2006 or 2007. Romania and Poland, among others, have only a few figures before 1983. Missing years are left out, not counted as zero. We also left out a 0 for Iceland in 2021, because it had been reporting about 1,000 a year.
- **Be careful with some breaks.** Germany changed how it collects the figures in 1996, and its number jumps from 98,000 in 1995 to 131,000. Moldova's population count drops by a quarter in 2014 and Georgia's by a sixth in 2015, which pushes up their rates. Albania's abortions fall from 5,600 in 2015 to 1,000 in 2017, and we found no explanation.
- **France is metropolitan France only** in 1976–1989, 1995 and 1996, as `area_note` says. Germany is East and West together throughout.
- **Ages don't always add up to the total.** In about 30 cases the age groups come to less, most of all in Poland in 2014.
- **Six countries in Eurostat's table are left out:** the United Kingdom, Russia, Belarus, Armenia, Azerbaijan and San Marino. Eurostat doesn't allow commercial reuse of data for countries outside the EU, its candidates and the European Free Trade Association. Kosovo isn't in the table.

## Source and licence

Source: Eurostat, tables [demo_fabort](https://ec.europa.eu/eurostat/databrowser/view/demo_fabort/default/table?lang=en), [demo_fabortind](https://ec.europa.eu/eurostat/databrowser/view/demo_fabortind/default/table?lang=en) and [demo_pjan](https://ec.europa.eu/eurostat/databrowser/view/demo_pjan/default/table?lang=en), retrieved 23 December 2026. The definitions are in Eurostat's [reference metadata](https://ec.europa.eu/eurostat/cache/metadata/en/demo_fer_esms.htm).

Licence: free to reuse with credit. [Eurostat's notice](https://ec.europa.eu/eurostat/help/copyright-notice) says: "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." The numbers of abortions are as published. The rates per 1,000 women aged 15 to 49 are DataHub's, and Eurostat is not responsible for them or for this version. DataHub's own work is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/europe-abortions/blob/main/.github/workflows/update.yml) downloads the tables on the 17th of March, June, September and December. The build stops if a table's layout changes or our rate doesn't fit Eurostat's. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
