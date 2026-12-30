"""One dated snapshot per export. Refuse typos instead of silently mixing periods."""
from os import environ
YEAR=environ.get('JIANGYIN_YEAR','2025')
if YEAR not in ('2017','2025'): raise ValueError('JIANGYIN_YEAR must be 2017 or 2025')
OLD=YEAR=='2017'
MONTH=YEAR+('-12' if OLD else '-09')
MODEL='v2/model/jiangyin-'+YEAR
