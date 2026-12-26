"""«Конец месяца. Бумажки не нужны.» (German, 26.12.2026) - one text for two places: first on the FleetDesk page (fleetdesk_pages.py)
and first in the section «Фирма» of the main pages (fleet_section.py). The picture is the last page of a client's sheet for a month,
made by the report service for an invented company: fleetdesk/<lang>-pdf.jpg."""
import html

SIZE = {"en": (1241, 1143), "ru": (1241, 1143), "he": (1241, 1034)}
T = {
"en": dict(
    h="End of the month. No paperwork needed.",
    a="How far you drove, how long you worked, how many trips, how long you waited, how much you refuelled: it was all recorded back on the road.",
    b="In VecturaBook you choose the period, a day, a week or a month, or a single client, and get a finished PDF. The client will ask what the waiting is for, and you have it all by the clock.",
    desk="The same report is in the FleetDesk window too: section “Reports”, any driver or client.",
    cap="PDF report for one client for November. Nordline, its drivers and clients are fictional."),
"ru": dict(
    h="Конец месяца. Бумажки не нужны.",
    a="Сколько проехал, сколько отработал, сколько ходок, сколько ждал, сколько заправил: всё записано ещё в дороге.",
    b="В VecturaBook выбираете срок, день, неделю или месяц, или одного клиента, и получаете готовый PDF. Клиент спросит, за что простой, а у вас всё по часам.",
    desk="Такой же отчёт есть и в окне FleetDesk: раздел «Отчёты», любой водитель или клиент.",
    cap="Отчёт PDF по одному клиенту за ноябрь. Фирма Nordline, её водители и клиенты вымышлены."),
"he": dict(
    h="סוף החודש. בלי ניירת.",
    a="כמה נסעתם, כמה עבדתם, כמה נסיעות, כמה חיכיתם, כמה תדלקתם: הכול נרשם עוד בדרך.",
    b="ב-VecturaBook בוחרים תקופה, יום, שבוע או חודש, או לקוח אחד, ומקבלים PDF מוכן. הלקוח ישאל על מה ההמתנה, ואצלכם הכול רשום לפי השעון.",
    desk="אותו דוח נמצא גם בחלון FleetDesk: בחלק «דוחות», לכל נהג או לקוח.",
    cap="דוח PDF ללקוח אחד לחודש נובמבר. החברה Nordline, הנהגים והלקוחות שלה בדויים."),
}


def block(lang, head, pad, desk=False):
    """head - the heading tag with its class; desk - the line about the window (the FleetDesk page only)."""
    t, (w, h), e = T[lang], SIZE[lang], html.escape
    tag = head.split()[0]
    line = f'\n{pad}        <p class="text-lg text-gray-700 font-semibold">{e(t["desk"])}</p>' if desk else ""
    return f'''{pad}<div class="grid md:grid-cols-2 gap-8 items-start" data-month="{lang}">
{pad}    <div>
{pad}        <{head}>{e(t["h"])}</{tag}>
{pad}        <p class="text-lg text-gray-700 mb-4">{e(t["a"])}</p>
{pad}        <p class="text-lg text-gray-700 mb-4">{e(t["b"])}</p>{line}
{pad}    </div>
{pad}    <figure><a href="fleetdesk/{lang}-pdf.jpg" target="_blank" rel="noopener"><img src="fleetdesk/{lang}-pdf.jpg" alt="{e(t["cap"])}" width="{w}" height="{h}" loading="lazy" class="w-full h-auto rounded-xl border border-gray-200 shadow-sm"></a><figcaption class="text-sm text-gray-600 mt-2">{e(t["cap"])}</figcaption></figure>
{pad}</div>'''
