"""أمثلة سريعة على أداة أرقام التليفون."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from arabic_phone import format_national, normalize, parse

numbers = [
    "0100 123 4567",
    "٠١١٢٣٤٥٦٧٨٩",
    "+20 12 3456 7890",
    "0020 15 1234 5678",
    "0223456789",
    "0403333333",
    "0100123456",
    "01991234567",
]

for number in numbers:
    info = parse(number)
    if info.valid:
        extra = info.operator or info.area or ""
        print(f"{number:<22} صالح   {info.e164:<15} {info.kind:<8} {extra}")
    else:
        print(f"{number:<22} غير صالح  {info.reason}")

print()
print("السعودية:", parse("0501234567", country="SA").e164)
print("الإمارات:", parse("0501234567", country="AE").e164)
print("الكويت  :", parse("51234567", country="KW").e164)
print("موحّد   :", normalize("٠١٠٠ ١٢٣ ٤٥٦٧"))
print("محلي    :", format_national("+201001234567"))
