"""سطر الأوامر: python -m arabic_phone"""

import argparse
import json
import sys

from . import COUNTRIES, format_national, normalize, parse


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="arabic_phone",
        description="تنظيف أرقام التليفون العربية والتحقق منها وكشف المشغل",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    for name, help_text in (("info", "كل تفاصيل الرقم"), ("normalize", "الرقم بصيغة دولية موحدة"),
                            ("national", "الرقم بصيغة محلية مقروءة")):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("number")
        p.add_argument("-c", "--country", help="كود الدولة الافتراضي لو الرقم محلي: " + ", ".join(sorted(COUNTRIES)))
        p.add_argument("--json", action="store_true", help="إخراج JSON")

    p = sub.add_parser("check", help="تحقق من مجموعة أرقام من ملف أو من المدخلات")
    p.add_argument("numbers", nargs="+")
    p.add_argument("-c", "--country")

    args = parser.parse_args(argv)

    if args.command == "info":
        info = parse(args.number, args.country)
        if args.json:
            print(json.dumps(info.as_dict(), ensure_ascii=False, indent=2))
        else:
            print(f"الرقم     : {info.raw}")
            print(f"صالح      : {'نعم' if info.valid else 'لا'}")
            if info.valid:
                print(f"الدولة    : {info.country_name} (+{COUNTRIES[info.country]['code']})")
                print(f"النوع     : {'موبايل' if info.kind == 'mobile' else 'أرضي'}")
                if info.operator:
                    print(f"المشغل    : {info.operator}")
                if info.area:
                    print(f"المنطقة   : {info.area}")
                print(f"دولي      : {info.e164}")
                print(f"دولي مقروء: {info.international}")
                print(f"محلي      : {info.national}")
            else:
                print(f"السبب     : {info.reason}")
        return 0 if info.valid else 1

    if args.command == "normalize":
        print(normalize(args.number, args.country))
        return 0

    if args.command == "national":
        print(format_national(args.number, args.country))
        return 0

    if args.command == "check":
        bad = 0
        for number in args.numbers:
            info = parse(number, args.country)
            mark = "صالح" if info.valid else "غير صالح"
            detail = info.e164 if info.valid else info.reason
            print(f"{number:<22} {mark:<10} {detail}")
            bad += 0 if info.valid else 1
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
