#!/usr/bin/env python3
"""Раздел «Фирма» (прежде «Автопарк», переименован в программе 01.12.2026) на главных страницах (index.html, ru.html, he.html) — один источник текста трёх языков
(задание German 18.11.2026, выходит с 2.8.2). Правка текста — здесь, потом `python3 fleet_section.py .`.

Раздел ставится между метками <!-- fleet:begin --> и <!-- fleet:end --> (первый запуск ставит их перед блоком
VecturaBook Pro). Слова программы — строки app/src/main/res/values[-ru|-iw]/strings.xml (common.md §3а), ключи
названы рядом. Снимки экранов: файлы fleet/<язык>-<N>.jpg (N — порядок); нет файлов языка — блока снимков нет.
"""
import html, re, sys
from site_links import fleet_guide
from pathlib import Path
from month_block import block as month_block

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
PAGES = {"en": "index.html", "ru": "ru.html", "he": "he.html"}
MAIL = "support@vecturabook.com"       # почта поддержки (German 18.11.2026): пересылка на облаке → почта German; та же в программе
WEB = "my.vecturabook.com"
EUR = {"1m": 15, "6m": 12, "1y": 10}   # € в месяц за машину — tools/billing/fleet_prices.py программы
TIERS = [3, 5, 10]

T = {
"en": dict(
    title="Company",                                            # fleet_title
    free_note="The driver's journal is free for a single driver, with no ads. Paid plans are only for a company — an owner with several trucks and drivers.",
    lead="For drivers, VecturaBook is free — journal, trips, refuels, PDF reports — as it has always been. "
         "Company — for the owner of a small company. "
         "New in version 2.9.1: \"Share my location with the company\" — the trip's track on the map, only during work for the company. "
         "On iPhone — all of Company, as on Android: \"Send a job\", \"Attach document for driver\", \"Diary\", \"Price\", \"Driver statuses\".",
    owner_h="For the company owner",
    owner=[
        ("fa-building", "<strong>Create a company</strong> right in the app: email, the code from the email, the company name."),  # fleet_create
        ("fa-key", "Add drivers and give each one a code (<strong>Get code</strong>); assign trucks and trailers."),  # fleet_add_driver, fleet_get_code
        ("fa-eye", "See every driver's shifts, trips, waiting, refuels and cargo — on the phone and in the online program "
                   "<a href=\"https://" + WEB + "\" target=\"_blank\" rel=\"noopener\" class=\"text-orange-600 hover:underline\">" + WEB + "</a>."),
    ],
    driver_h="For the driver",
    driver=[
        ("fa-right-to-bracket", "The driver enters the code from the company in the app — <strong>Join the company</strong>."),  # fleet_join_button
        ("fa-book", "<strong>My journal</strong> and the company journal are kept apart; switching between them takes one tap."),  # journal_own
        ("fa-box-archive", "A driver who leaves the company keeps their own history: My journal does not change, "
                           "and the company journal stays on the phone for viewing and PDF reports."),  # fleet_leave_confirm
        ("fa-hand-holding-heart", "<strong>The driver never pays.</strong>"),
    ],
    price_h="Company subscription",                             # fleet_billing_title
    trial="Beta testing — free for now. The prices below apply after the beta.",   # fleet_beta_free
    hero_beta="Company: beta testing — free for now.",   # fleet_title, fleet_beta_free
    per_truck="Price per truck per month",
    periods={"1m": "1 month", "6m": "6 months", "1y": "1 year"},   # fleet_billing_period_*
    tier="Up to {n} trucks",                                  # fleet_billing_tier
    month="Prices are per month; in brackets — the total for the whole period. When paying for 6 months or a year, the whole sum is charged at once; the store shows the exact price in the local currency.",
    total={"6m": "{v} for 6 months", "1y": "{v} for a year"},
    plan_h="Plan",
    more="More than 10 trucks — by arrangement: ",
    pay="You can buy the company subscription in the version from Google Play or the App Store.",   # fleet_billing_no_store
    shots_h="Screenshots",
    desk=('Company on a computer — the dispatcher window FleetDesk: ', 'fleetdesk.html', 'FleetDesk for Windows and Linux'),
    guide="How to set up a company and work with it — the guide for the company: ", guide_web="Guide on help.vecturabook.com",   # руководство: site_links.fleet_guide
),
"ru": dict(
    title="Фирма",                                            # fleet_title
    free_note="Журнал водителя для одиночного водителя — бесплатно и без рекламы. Платные тарифы — только для фирмы: владельца с несколькими машинами и водителями.",
    lead="Для водителя VecturaBook бесплатна — журнал, рейсы, заправки, отчёты PDF, как и была. "
         "«Фирма» — для владельца небольшой фирмы. "
         "Новое в версии 2.9.1: «Делиться местом с фирмой» — трек рейса на карте, только во время работы на фирму. "
         "На iPhone — вся «Фирма», как на Android: «Отправить задание», «Приложить документ для водителя», «Дневник», «Цена», «Статусы водителей».",
    owner_h="Владельцу фирмы",
    owner=[
        ("fa-building", "<strong>Завести фирму</strong> можно прямо в программе: почта, код из письма, название фирмы."),
        ("fa-key", "Водители добавляются в фирму и получают коды (<strong>Получить код</strong>); им назначаются машины и прицепы."),
        ("fa-eye", "Смены, рейсы, ожидание, заправки и груз каждого водителя видны на телефоне и в программе онлайн "
                   "<a href=\"https://" + WEB + "\" target=\"_blank\" rel=\"noopener\" class=\"text-orange-600 hover:underline\">" + WEB + "</a>."),
    ],
    driver_h="Водителю",
    driver=[
        ("fa-right-to-bracket", "Код от фирмы вводится в программе — <strong>Войти в фирму</strong>."),
        ("fa-book", "<strong>Мой журнал</strong> и журнал фирмы ведутся раздельно, переключение — одним касанием."),
        ("fa-box-archive", "Водитель, покинувший фирму, сохраняет свою историю: Мой журнал не меняется, "
                           "а журнал фирмы остаётся на телефоне для просмотра и отчётов PDF."),
        ("fa-hand-holding-heart", "<strong>Водитель никогда не платит.</strong>"),
    ],
    price_h="Подписка фирмы",
    trial="Бета-тестирование, пока бесплатно. Цены ниже — после бета-тестирования.",   # fleet_beta_free
    hero_beta="Фирма: бета-тестирование, пока бесплатно.",   # fleet_title, fleet_beta_free
    per_truck="Цена за машину в месяц",
    periods={"1m": "1 месяц", "6m": "6 месяцев", "1y": "1 год"},
    tier="До {n} машин",
    month="Цены — за месяц, в скобках — сумма за весь срок. При оплате за полгода или год сумма списывается сразу; точную цену в местной валюте показывает магазин.",
    total={"6m": "{v} за полгода", "1y": "{v} за год"},
    plan_h="Пакет",
    more="Более 10 машин — по договорённости: ",
    pay="Оплатить фирму можно в версии из Google Play или App Store.",
    shots_h="Снимки экранов",
    desk=('Фирма на компьютере — окно диспетчера FleetDesk: ', 'fleetdesk-ru.html', 'FleetDesk для Windows и Linux'),
    guide="Как завести фирму и работать с ней — руководство для фирмы: ", guide_web="Руководство на help.vecturabook.com",   # руководство: site_links.fleet_guide
),
"he": dict(
    title="החברה",                                            # fleet_title
    free_note="יומן הנהג חינמי לנהג יחיד, בלי פרסומות. חבילות בתשלום — רק לחברה: בעלים עם כמה משאיות ונהגים.",
    lead="לנהג VecturaBook חינמית — יומן, נסיעות, תדלוקים, דוחות PDF — כמו תמיד. "
         "«החברה» — לבעלים של חברה קטנה. "
         "חדש בגרסה 2.9.1: «לשתף את המיקום עם החברה» — מסלול הנסיעה על המפה, רק בזמן עבודה עבור החברה. "
         "ב-iPhone — «החברה» כולה, כמו ב-Android: «שלח משימה», «צרף מסמך לנהג», «יומן», «מחיר», «סטטוסי נהגים».",
    owner_h="לבעלים של החברה",
    owner=[
        ("fa-building", "<strong>פתח חברה</strong> — ישירות באפליקציה: דוא״ל, הקוד מהמייל, שם החברה."),
        ("fa-key", "מוסיפים נהגים ונותנים לכל אחד קוד (<strong>קבל קוד</strong>); משייכים להם משאיות ונגררים."),
        ("fa-eye", "המשמרות, הנסיעות, ההמתנה, התדלוקים והמשא של כל נהג — בטלפון ובתוכנית באינטרנט "
                   "<a href=\"https://" + WEB + "\" target=\"_blank\" rel=\"noopener\" class=\"text-orange-600 hover:underline\" dir=\"ltr\">" + WEB + "</a>."),
    ],
    driver_h="לנהג",
    driver=[
        ("fa-right-to-bracket", "את הקוד מהחברה מזינים באפליקציה — <strong>הצטרף לחברה</strong>."),
        ("fa-book", "<strong>היומן שלי</strong> ויומן החברה נפרדים; המעבר ביניהם — בנגיעה אחת."),
        ("fa-box-archive", "נהג שעזב את החברה שומר את ההיסטוריה שלו: היומן שלי לא משתנה, "
                           "ויומן החברה נשאר בטלפון לצפייה ולדוחות PDF."),
        ("fa-hand-holding-heart", "<strong>הנהג אף פעם לא משלם.</strong>"),
    ],
    price_h="מנוי לחברה",
    trial="בדיקת בטא — בינתיים בחינם. המחירים למטה — אחרי בדיקת הבטא.",   # fleet_beta_free
    hero_beta="חברה: בדיקת בטא — בינתיים בחינם.",   # fleet_title, fleet_beta_free
    per_truck="מחיר למשאית לחודש",
    periods={"1m": "חודש אחד", "6m": "6 חודשים", "1y": "שנה אחת"},
    tier="עד {n} משאיות",
    month="המחירים לחודש; בסוגריים — הסכום לכל התקופה. בתשלום לחצי שנה או לשנה הסכום כולו נגבה מיד; את המחיר המדויק במטבע המקומי מציגה החנות.",
    total={"6m": "{v} לחצי שנה", "1y": "{v} לשנה"},
    plan_h="חבילה",
    more="יותר מ-10 משאיות — בהסכמה: ",
    pay="אפשר לקנות מנוי לחברה בגרסה מ-Google Play או מ-App Store.",
    shots_h="צילומי מסך",
    desk=('החברה על המחשב — חלון הסדרן FleetDesk: ', 'fleetdesk-he.html', 'FleetDesk ל-Windows ול-Linux'),
    guide="איך פותחים חברה ואיך עובדים איתה — מדריך לחברה: ", guide_web="המדריך ב-help.vecturabook.com",   # руководство: site_links.fleet_guide
),
}


def li(items):
    return "\n".join(
        '                    <li class="flex items-start gap-3"><i class="fa-solid %s text-orange-500 mt-1.5 w-5 text-center shrink-0" aria-hidden="true"></i><span>%s</span></li>' % (ic, tx)
        for ic, tx in items)


def shots(lang, t):
    files = sorted(SITE.glob("fleet/%s-*.jpg" % lang), key=lambda p: int(re.sub(r"\D", "", p.stem.split("-", 1)[1]) or 0))
    if not files:
        return ""
    imgs = "\n".join(
        '                <img src="fleet/%s" alt="%s" loading="lazy" class="w-full h-auto rounded-xl border border-gray-200 shadow-sm">' % (p.name, html.escape(t["title"]))
        for p in files)
    return ('            <h3 class="text-xl font-bold text-gray-900 mb-4">%s</h3>\n'
            '            <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4 mb-10 items-start" data-fleet-shots="%s">\n%s\n            </div>\n') % (t["shots_h"], lang, imgs)


MONTHS = {"1m": 1, "6m": 6, "1y": 12}


def cell(t, period, per_month, cls):
    """Цена в месяц; у полугода и года — сумма за весь срок в скобках (German 18.11.2026)."""
    out = '<td class="px-1.5 md:px-3 py-2 align-top%s" data-eur="%d"><bdi dir="ltr">%d €</bdi>' % (cls, per_month, per_month)
    if period in t["total"]:
        v = '<bdi dir="ltr">%d €</bdi>' % (per_month * MONTHS[period])
        out += '<br><span class="text-xs font-normal text-gray-500" data-eur-total="%d">(%s)</span>' % (
            per_month * MONTHS[period], t["total"][period].format(v=v))
    return out + '</td>'


def section(lang):
    t = T[lang]
    guide = fleet_guide(lang)
    head_row = "".join('<th class="px-1.5 md:px-3 py-2 font-semibold text-start">%s</th>' % t["periods"][p] for p in EUR)
    per_row = "".join(cell(t, p, EUR[p], ' font-bold text-gray-900') for p in EUR)
    rows = "\n".join(
        '                        <tr class="border-t border-gray-200"><td class="px-1.5 md:px-3 py-2 align-top">%s</td>%s</tr>' % (
            t["tier"].format(n=n), "".join(cell(t, p, n * EUR[p], '') for p in EUR))
        for n in TIERS)
    return f'''<!-- fleet:begin — раздел «Фирма» (German 18.11.2026, 2.8.2; название — 01.12.2026; новое — 2.9.1). Не править руками: fleet_section.py -->
    <section id="fleet" data-fleet="{lang}" class="container mx-auto px-6 mb-14 max-w-4xl">
        <div class="bg-white border border-gray-200 rounded-2xl p-4 md:p-8 shadow-sm">
            <h2 class="text-3xl font-bold text-gray-900 mb-4 pb-2 border-b-2 border-orange-500 inline-block"><i class="fa-solid fa-truck-ramp-box text-orange-500" aria-hidden="true"></i> {t["title"]}</h2>
            <div class="mb-10">
{month_block(lang, 'h3 class="text-2xl font-bold text-gray-900 mb-4"', " " * 16)}
            </div>
            <p class="text-lg text-gray-700 mb-8">{t["lead"]}</p>
            <div class="grid md:grid-cols-2 gap-8 mb-10">
                <div>
                <h3 class="text-xl font-bold text-gray-900 mb-4">{t["owner_h"]}</h3>
                <ul class="space-y-3 text-gray-700">
{li(t["owner"])}
                </ul>
                </div>
                <div>
                <h3 class="text-xl font-bold text-gray-900 mb-4">{t["driver_h"]}</h3>
                <ul class="space-y-3 text-gray-700">
{li(t["driver"])}
                </ul>
                </div>
            </div>
{shots(lang, t)}            <div class="bg-orange-50 border border-orange-200 rounded-2xl p-3 md:p-6">
                <h3 class="text-xl font-bold text-gray-900 mb-2">{t["price_h"]}</h3>
                <p class="text-green-800 bg-green-50 border border-green-200 rounded-xl px-3 py-2 mb-3" data-free-note><i class="fa-solid fa-circle-check text-green-600" aria-hidden="true"></i> {t["free_note"]}</p>
                <p class="text-gray-800 font-semibold mb-4" data-beta-note>{t["trial"]}</p>
                <div class="overflow-x-auto mb-4">
                    <table class="w-full text-start text-gray-700 text-xs sm:text-sm md:text-base">
                        <thead><tr class="text-gray-900"><th class="px-1.5 md:px-3 py-2 font-semibold text-start">{t["plan_h"]}</th>{head_row}</tr></thead>
                        <tbody>
                        <tr class="border-t border-gray-200 bg-white/60"><td class="px-1.5 md:px-3 py-2 font-semibold align-top">{t["per_truck"]}</td>{per_row}</tr>
{rows}
                        </tbody>
                    </table>
                </div>
                <p class="text-gray-600 text-sm mb-2">{t["month"]}</p>
                <p class="text-gray-700 mb-2">{t["more"]}<a href="mailto:{MAIL}?subject=VecturaBook%20{html.escape(t["title"])}" class="text-orange-600 hover:underline" dir="ltr">{MAIL}</a></p>
                <p class="text-gray-700">{t["pay"]}</p>
            </div>
            <p class="text-gray-700 mt-6"><i class="fa-solid fa-book-open text-orange-500" aria-hidden="true"></i> {t["guide"]}<a href="{guide[0]}" target="_blank" rel="noopener" class="text-orange-600 hover:underline">{t["guide_web"]}</a> · <a href="{guide[1]}" target="_blank" rel="noopener" class="text-orange-600 hover:underline" dir="ltr">PDF</a></p>
            <p class="text-gray-700 mt-3"><i class="fa-solid fa-desktop text-orange-500" aria-hidden="true"></i> {t["desk"][0]}<a href="{t["desk"][1]}" class="text-orange-600 hover:underline">{t["desk"][2]}</a></p>
        </div>
    </section>
    <!-- fleet:end -->'''


def hero_note(lang):
    """Бесплатность в первом экране главной (German 28.11.2026) — та же строка, что у цен фирмы."""
    return ('<!-- free:begin — из fleet_section.py, руками не править -->\n'
            '        <p class="inline-flex items-center gap-2 text-base md:text-lg text-green-800 bg-green-50 border border-green-200 '
            'rounded-2xl px-4 py-2 mb-8 max-w-2xl mx-auto" data-free-note><i class="fa-solid fa-circle-check text-green-600" aria-hidden="true"></i>'
            '<span>%s<br><strong data-beta-note>%s</strong></span></p>\n        <!-- free:end -->' % (T[lang]["free_note"], T[lang]["hero_beta"]))


HERO_ANCHOR = re.compile(r'(<p id="content-hero-subtitle".*?</p>)', re.S)

ANCHOR = "<!-- VecturaBook Pro (решение German 04.11.2026)"
for lang, name in PAGES.items():
    p = SITE / name
    s = p.read_text(encoding="utf-8")
    new = section(lang)
    if "<!-- fleet:begin" in s:
        s2 = re.sub(r"<!-- fleet:begin.*?<!-- fleet:end -->", lambda _: new, s, count=1, flags=re.S)
    else:
        i = s.index(ANCHOR)
        s2 = s[:i] + new + "\n\n    " + s[i:]
    hn = hero_note(lang)
    if "<!-- free:begin" in s2:
        s2 = re.sub(r"<!-- free:begin.*?<!-- free:end -->", lambda _: hn, s2, count=1, flags=re.S)
    else:
        s2, k = HERO_ANCHOR.subn(lambda m: m.group(1) + "\n        " + hn, s2, count=1)
        assert k == 1, name
    if s2 != s:
        p.write_text(s2, encoding="utf-8")
        print("обновлён", name)
    else:
        print("без изменений", name)
