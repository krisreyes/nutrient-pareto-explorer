#!/usr/bin/env python3
"""Generate embedded SR Legacy data from the official USDA ZIP."""
from pathlib import Path
from urllib.request import urlretrieve
from collections import defaultdict
import csv, json, io, math, zipfile, argparse
URL="https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip"
parser=argparse.ArgumentParser()
parser.add_argument("--zip",type=Path, default=Path("sr-legacy.zip"))
args=parser.parse_args()
if not args.zip.exists(): urlretrieve(URL,args.zip)
z=zipfile.ZipFile(args.zip)
def table(name):
    return csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.endswith("/"+name))),encoding="utf-8-sig"))
foods=list(table("food.csv"))
cats={int(x["id"]):x["description"] for x in table("food_category.csv")}
want={"1003":"protein","1004":"fat","1005":"carbs","1008":"kcal","1079":"fiber","1093":"sodium"}
d=defaultdict(dict)
for r in table("food_nutrient.csv"):
    if r["nutrient_id"] in want and r["amount"]!="":
        v=float(r["amount"])
        if math.isfinite(v) and v>=0: d[r["fdc_id"]][want[r["nutrient_id"]]]=v
rows=[]; excluded=0
for x in foods:
    v=d[x["fdc_id"]]
    if not all(k in v for k in ('protein','fat','kcal')) or v['kcal']<=0 or v['protein']>100 or v['fat']>100:
        excluded+=1;continue
    rows.append([int(x['fdc_id']),x['description'],int(x['food_category_id']),v['kcal'],v['protein'],v['fat'],v.get('carbs'),v.get('fiber'),v.get('sodium')])
# A compact array is intentionally encoded directly into the page; no fetch.
rows.sort(key=lambda r:r[1].lower())
out={'source':'USDA FoodData Central SR Legacy (April 2018)','release':'2018-04','total':len(foods),'excluded':excluded,'categories':cats,'foods':rows}
Path('dataset.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(f"Embedded {len(rows)} of {len(foods)} USDA foods; excluded {excluded} missing/invalid core values or zero energy; {sum(r[5]==0 and r[4]>0 for r in rows)} positive-protein, zero-fat records.")
