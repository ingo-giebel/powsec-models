"""Download the raw files of the protocol's sources. Prints sizes and dates, never values."""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

OUT = Path(sys.argv[1])
UA = {'User-Agent': 'research-script/1.0'}


def get(name, url):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and p.stat().st_size:
        return p.read_bytes()
    for wait in (3, 15, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                b = r.read()
            break
        except Exception as e:
            print(name, 'ERR', str(e)[:100], flush=True)
            if wait is None or '403' in str(e) or '404' in str(e):
                return None
            time.sleep(wait)
    p.write_bytes(b)
    print(name, len(b), url, flush=True)
    time.sleep(0.4)
    return b


get('fsi/fsi.csv', 'https://www.financialresearch.gov/financial-stress-index/data/fsi.csv')
get('fsi/revisions.xlsx', 'https://www.financialresearch.gov/financial-stress-index/files/FSI_Revision_History_2023-06-27.xlsx')
for y in range(2011, 2027):
    for k in ('yield', 'real_yield'):
        get(f'treasury/{k}_{y}.csv', f'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{y}/all?type=daily_treasury_{k}_curve&field_tdr_date_value={y}&page&_format=csv')
get('ecb/usd.csv', 'https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?format=csvdata&detail=dataonly')
get('fed/h41.zip', 'https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip')
page = 1
while True:
    q = urllib.parse.urlencode({'filter': 'record_date:gte:2011-01-01', 'sort': 'record_date', 'page[size]': 10000, 'page[number]': page})
    b = get(f'tga/page{page}.json', 'https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance?' + q)
    if b is None or page >= json.loads(b)['meta']['total-pages']:
        break
    page += 1
for y in range(2013, 2027):
    get(f'rrp/{y}.json', f'https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json?startDate={y}-01-01&endDate={y}-12-31')
get('fomc/calendar.htm', 'https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm')
for y in range(2011, 2021):
    get(f'fomc/{y}.htm', f'https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm')
o = 'https://obamawhitehouse.archives.gov/sites/default/files/omb/inforeg/statpolicy/'
b = 'https://bidenwhitehouse.archives.gov/wp-content/uploads/'
S = {2011: o + 'pei_calendar_2011.pdf', 2015: o + 'pfei-schedule-of-release-dates-2015-updated.pdf',
     2017: o + 'final_pei_schedule_of_release_dates_2017.a.pdf',
     2018: b + 'legacy_drupal_files/omb/reports/pei_schedule_release_dates_2018_all_v2.pdf',
     2019: b + '2018/09/pfei_schedule_releasedates_2019.pdf', 2020: b + '2019/09/pfei_schedule_release_dates_2020.pdf',
     2021: b + '2020/09/pfei_schedule_release_dates_2021.pdf', 2022: b + '2021/09/pfei_schedule_release_dates_2022.pdf',
     2023: b + '2022/09/pfei_schedule_release_dates_2023.pdf', 2024: b + '2023/09/pfei_schedule_release_dates_2024.pdf',
     2025: b + '2024/09/pfei_schedule_release_dates_cy2025_09202024.pdf',
     2026: 'https://www.whitehouse.gov/wp-content/uploads/2025/09/pfei_schedule_release_dates_cy2026.pdf'}
for y in (2012, 2013, 2014, 2016):
    S[y] = o + f'pfei-schedule-of-release-dates-{y}.pdf'
for y in sorted(S):
    get(f'omb/{y}.pdf', S[y])
print('DONE')
