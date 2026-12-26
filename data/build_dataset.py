"""Builds the offline reference dataset. Typical room-temperature values from
general engineering knowledge, NOT source-verified. Check a datasheet before use."""
import csv, json
from pathlib import Path

# name | thermal conductivity W/mK | yield MPa | hardness HV | density g/cm3   (- = not listed)
ROWS = """
AISI 1018|51|370|130|7.87
AISI 1020|51|350|120|7.87
AISI 1045|49|450|180|7.85
AISI 1095|46|570|270|7.85
AISI 4140|42|655|300|7.85
AISI 4340|44|860|350|7.85
AISI 52100|46|-|800|7.81
AISI 8620|46|385|160|7.85
AISI 304|16|215|160|8.00
AISI 316|16|240|160|8.00
AISI 316L|16|200|150|8.00
AISI 321|16|240|160|8.02
AISI 410|25|310|170|7.75
AISI 420|25|345|200|7.75
AISI 440C|24|450|270|7.65
AISI 430|26|310|160|7.70
17-4 PH stainless|18|1170|380|7.80
Duplex 2205|19|450|260|7.80
H13 tool steel|25|1380|500|7.80
D2 tool steel|20|-|700|7.70
M2 tool steel|21|-|800|8.16
Maraging 300|25|1900|540|8.00
Gray cast iron|48|-|220|7.15
Ductile cast iron|33|310|190|7.10
Compacted graphite iron|38|300|210|7.10
Al 1100|222|35|28|2.71
Al 2024-T3|121|345|137|2.78
Al 5052-H32|138|193|68|2.68
Al 5083|117|145|80|2.66
Al 6061-T6|167|276|107|2.70
Al 6063-T5|209|145|70|2.70
Al 7075-T6|130|503|175|2.81
A356-T6|151|205|90|2.68
AlSi10Mg|130|230|110|2.67
Pure copper|398|70|50|8.94
C11000 copper|388|69|50|8.89
Brass C26000|120|125|70|8.53
Brass C36000|115|150|100|8.50
Phosphor bronze C51000|69|345|160|8.86
Aluminium bronze C95400|59|240|170|7.45
Beryllium copper C17200|107|1100|380|8.25
CuCrZr|320|300|130|8.90
Pure titanium Grade 2|16|275|145|4.51
Ti-6Al-4V|6.7|880|340|4.43
Ti-5Al-2.5Sn|7.8|800|320|4.48
Inconel 600|14.9|310|170|8.47
Inconel 625|9.8|460|220|8.44
Inconel 718|11.4|1030|350|8.19
Hastelloy C-276|10.2|355|190|8.89
Waspaloy|11|795|350|8.19
Monel 400|22|240|130|8.80
Invar 36|10.5|275|140|8.05
Kovar|17|345|160|8.36
Nickel 200|70|150|110|8.89
Magnesium AZ31B|96|200|60|1.77
Magnesium AZ91D|72|160|65|1.81
Zinc Zamak 3|113|220|85|6.60
Pure nickel 201|79|105|90|8.89
Pure iron|80|120|80|7.87
Tungsten|173|750|350|19.25
Molybdenum|138|450|230|10.22
Tantalum|57|170|100|16.69
Niobium|54|105|80|8.57
Chromium|94|-|1060|7.19
Cobalt|100|-|310|8.90
Zirconium|22|230|150|6.51
Zircaloy-4|21.5|380|200|6.56
Stellite 6|14.8|540|420|8.44
Lead|35|-|5|11.34
Tin|67|-|5|7.31
Silver|429|55|25|10.49
Gold|318|-|25|19.32
Platinum|72|-|40|21.45
SiC|120|-|2600|3.21
Si3N4|30|-|1550|3.20
Al2O3|30|-|1800|3.95
AlN|170|-|1100|3.26
ZrO2 (Y-TZP)|2.5|-|1250|6.05
B4C|35|-|3000|2.52
WC-Co|85|-|1500|14.90
TiC|21|-|3000|4.93
TiN|19|-|2100|5.40
TiB2|65|-|3200|4.52
MgO|45|-|700|3.58
BeO|270|-|1200|3.01
Mullite|6|-|1200|3.17
Cordierite|3|-|800|2.60
Fused silica|1.4|-|900|2.20
Borosilicate glass|1.2|-|580|2.23
Graphite (isostatic)|100|-|-|1.80
Diamond|2000|-|9000|3.52
PEEK|0.25|95|-|1.30
PTFE|0.25|23|-|2.17
Nylon 6/6|0.25|75|-|1.14
Polycarbonate|0.20|62|-|1.20
UHMWPE|0.45|22|-|0.93
"""
PROPS = [("Thermal conductivity", "W/mK"), ("Yield strength", "MPa"), ("Hardness", "HV"), ("Density", "g/cm3")]

def build(folder=Path(__file__).parent):
    records, names = [], set()
    for line in ROWS.strip().splitlines():
        name, *values = line.split("|")
        assert name not in names and len(values) == 4, line
        names.add(name)
        for (prop, unit), value in zip(PROPS, values):
            if value != "-":
                records.append({"material": name, "property": prop, "value": float(value), "unit": unit,
                                "temperature_c": 25, "status": "Unverified typical value"})
    with open(folder / "materials_reference.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
    with open(folder / "materials_qa.jsonl", "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps({"question": f"What is the {r['property'].lower()} of {r['material']}?",
                "answer": f"Typical {r['property'].lower()} of {r['material']} is about {r['value']:g} {r['unit']} near 25 °C (unverified reference value)."}, ensure_ascii=False) + "\n")
    return records

if __name__ == "__main__":
    print(len(build()), "entries written")
