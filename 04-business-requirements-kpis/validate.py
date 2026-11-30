"""Execute boundary fixtures against the same SLA comparison used in analysis.sql."""
import sqlite3
c=sqlite3.connect(':memory:')
for hours,seconds,expected in [(24,0,1),(24,1,0),(23,3599,1)]:
    result=c.execute("SELECT ROUND((julianday(datetime('2025-10-01T00:00:00',?))-julianday('2025-10-01T00:00:00'))*24,6)<=24",(f'+{hours*3600+seconds} seconds',)).fetchone()[0]
    assert result==expected
for seconds,expected in [(86400,0),(86401,1)]:
    result=c.execute("SELECT ROUND((julianday(datetime('2025-10-01T00:00:00',?))-julianday('2025-10-01T00:00:00'))*24,6)>24",(f'+{seconds} seconds',)).fetchone()[0]
    assert result==expected
print('Five exact-boundary SLA/overdue fixtures passed')
