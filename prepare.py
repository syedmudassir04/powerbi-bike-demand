"""Rebuild the dashboard table from UCI. Pass an existing ZIP to work offline."""
from pathlib import Path
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
import sys
import pandas as pd
import numpy as np

URL = 'https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip'
records = 17379
months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

def transform(z):
    df = pd.read_csv(z.open('hour.csv'))
    keys = ['Year','Month','Hour','Day type','Weather','Weekday']
    count = 'Hours'
    assert (df['cnt']==df.casual+df.registered).all()
    data = pd.DataFrame({
        'Year':(df.yr+2011).astype(str),'Month':df.mnth.map(dict(enumerate(months,1))),
        'Hour':df.hr.map(lambda n:f'{n:02}:00'),
        'Day type':np.where(df.workingday,'Workday','Weekend or holiday'),
        'Weather':df.weathersit.map({1:'Clear',2:'Mist',3:'Light rain or snow',4:'Severe'}),
        'Weekday':df.weekday.map(dict(enumerate(['Sun','Mon','Tue','Wed','Thu','Fri','Sat']))),
        'Hours':1,'Rides':df.cnt,'Members':df.registered,'Casual':df.casual
    })
    assert len(df) == records, 'Unexpected source size. Check the UCI version.'
    assert data.notna().all().all(), 'Review missing or unmatched categories.'
    grouped = data.groupby(keys, observed=True, as_index=False, sort=True).sum()
    assert grouped[count].sum() == len(data)
    return grouped.round(6)

if __name__ == '__main__':
    src = Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else urlopen(URL, timeout=120).read()
    with ZipFile(BytesIO(src)) as archive:
        out = transform(archive)
    out.to_csv(Path(__file__).parent / 'data.csv', index=False, lineterminator='\n')
    print(f'Wrote {len(out):,} groups')
