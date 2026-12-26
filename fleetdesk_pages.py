#!/usr/bin/env python3
"""Источник трёх страниц FleetDesk (задание German 25.12.2026): тексты — здесь, потом `python3 pro_pages.py . && python3 fleetdesk_pages.py .`.
Голова, шапка и подвал берутся из страниц VecturaBook Pro как есть. Слова разделов и кнопок — строки окна (FleetDesk.Api/Text/Strings.cs).
Файлы лежат на облаке: fleet.vecturabook.com/download/ — версия и суммы ниже меняются вместе с ними."""
import html, re, sys
from pathlib import Path
from month_block import block as month_block

SITE = Path(sys.argv[1])
PAGES = {"en": ("pro.html", "fleetdesk.html"), "ru": ("pro-ru.html", "fleetdesk-ru.html"), "he": ("pro-he.html", "fleetdesk-he.html")}
V = "0.8.2"
WHERE = "https://fleet.vecturabook.com/download/"
FILES = {"win": (f"FleetDesk-win-x64-{V}-setup.exe", 14608060, "0a844c13e080b35dbe50d469deb345e0bfcea251165a5702f5a422e309e74c6f"),
         "deb": (f"fleetdesk_{V}_amd64.deb", 12446616, "981ea738e754170824e1099a8d0c2e911ed9b68df53d1dc34c0b474f080b9f7e")}
SHOT = (1147, 632)

T = {
"en": dict(
    title="FleetDesk — the dispatcher window of VecturaBook",
    desc="FleetDesk shows your VecturaBook company on a computer: vehicles, map, jobs, status feed, diary. Windows and Linux. Beta testing, free for now.",
    h1a="FleetDesk", h1b="your company on a big screen",
    lead="The company you created in VecturaBook opens on a computer: vehicles, drivers, jobs and statuses in one window. "
         "Drivers keep working in VecturaBook on their phones. Made by a driver for drivers.",
    beta="Beta testing, free for now.", win="Download for Windows", deb="Download for Linux", mb="MB",
    under="Version {v}. Windows 10 and 11, 64-bit. Debian 12 and Ubuntu 22.04 or newer.",
    feat_h="What is in the window",
    feats=[("fa-truck", "Vehicles", "Every vehicle in one list: driver, trailer, current job, where it is heading and the latest status."),
           ("fa-map-location-dot", "Map", "The latest position and the trip's track of drivers who share their location with the company. Only during work for the company."),
           ("fa-clipboard-list", "Jobs", "Client, driver, tractor and trailer, cargo, price, stops and the document. The job goes to the driver's phone."),
           ("fa-list-check", "Status feed", "Driving, loaded, unloading, overnight stop: who, when and where."),
           ("fa-calendar-days", "Diary", "The month by days: drafts, sent and done jobs."),
           ("fa-screwdriver-wrench", "Service and inspection", "Deadlines by date, mileage or engine hours. Overdue ones come first.")],
    start_h="How to start",
    start=["Create a company in VecturaBook on your phone: “Create a company”.",
           "Install FleetDesk and press “VecturaBook cloud”.",
           "Enter the email of your VecturaBook account and the code from the email. The window remembers this computer."],
    net="Company management needs the internet.",
    warn_h="Windows will show a warning",
    warn=["FleetDesk does not have a publisher's signature yet, so Windows does not know who released the file. On the first start SmartScreen shows “Windows protected your PC”.",
          "If you downloaded the file from this page, press “More info”, then “Run anyway”. The browser may also ask whether to keep the file.",
          "If in doubt, compare the file's SHA-256 with the one below. If it differs, do not run the file."],
    check="In PowerShell:", mac_h="Mac",
    mac="The Mac version is not here yet: it needs Apple's signature. Without it macOS blocks a program downloaded from a website, and we do not want to ask you to get around that protection.",
    shots_h="Screenshots", shots_note="The company Nordline Logistics, its drivers, clients and vehicles are fictional.",
    shots=["Vehicles: who is on a trip, with which trailer and where to", "Map: the track of a trip", "Jobs: the list and the card of a job", "Status feed: what every driver is doing"],
    ask_h="Questions", ask="Write to us: "),
"ru": dict(
    title="FleetDesk — окно диспетчера VecturaBook",
    desc="FleetDesk показывает фирму из VecturaBook на компьютере: машины, карта, задания, лента статусов, дневник. Windows и Linux. Бета-тестирование, пока бесплатно.",
    h1a="FleetDesk", h1b="фирма на большом экране",
    lead="Фирма, заведённая в VecturaBook, открывается на компьютере: машины, водители, задания и статусы в одном окне. "
         "Водители по-прежнему работают в VecturaBook на телефоне. Сделано водителем для водителей.",
    beta="Бета-тестирование, пока бесплатно.", win="Скачать для Windows", deb="Скачать для Linux", mb="МБ", point=",",
    under="Версия {v}. Windows 10 и 11, 64-разрядная. Debian 12, Ubuntu 22.04 и новее.",
    feat_h="Что есть в окне",
    feats=[("fa-truck", "Машины", "Все машины одним списком: водитель, прицеп, текущее задание, куда едет и последний статус."),
           ("fa-map-location-dot", "Карта", "Последнее место и трек рейса водителей, которые делятся местом с фирмой. Только во время работы на фирму."),
           ("fa-clipboard-list", "Задания", "Клиент, водитель, тягач и прицеп, груз, цена, точки и документ. Задание уходит водителю на телефон."),
           ("fa-list-check", "Лента статусов", "Едет, погрузился, разгрузка, на ночёвке: кто, когда и где."),
           ("fa-calendar-days", "Дневник", "Месяц по дням: заготовки, отправленные и выполненные задания."),
           ("fa-screwdriver-wrench", "ТО и техосмотр", "Сроки по дате, пробегу или моточасам. Просроченное стоит первым.")],
    start_h="Как начать",
    start=["Завести фирму в VecturaBook на телефоне: «Завести фирму».",
           "Установить FleetDesk и нажать «Облако VecturaBook».",
           "Ввести почту своей учётки VecturaBook и код из письма. Окно запомнит этот компьютер."],
    net="Для управления фирмой нужен интернет.",
    warn_h="Windows покажет предупреждение",
    warn=["У FleetDesk пока нет подписи издателя, поэтому Windows не знает, кто выпустил файл. При первом запуске SmartScreen покажет окно «Система Windows защитила ваш компьютер».",
          "Если файл скачан с этой страницы, нажмите «Подробнее», затем «Выполнить в любом случае». Браузер тоже может спросить, сохранить ли файл.",
          "Есть сомнения — сравните SHA-256 файла с суммой ниже. Не совпала — файл не запускайте."],
    check="В PowerShell:", mac_h="Mac",
    mac="Версии для Mac здесь пока нет: ей нужна подпись Apple. Без неё macOS не открывает программу, скачанную с сайта, а просить вас обходить эту защиту мы не хотим.",
    shots_h="Снимки экранов", shots_note="Фирма Nordline Logistics, её водители, клиенты и машины вымышлены.",
    shots=["Машины: кто в рейсе, с каким прицепом и куда едет", "Карта: трек рейса", "Задания: список и карточка задания", "Лента статусов: чем занят каждый водитель"],
    ask_h="Вопросы", ask="Пишите: "),
"he": dict(
    title="FleetDesk — חלון הסדרן של VecturaBook",
    desc="FleetDesk מציג את החברה מ-VecturaBook על המחשב: רכבים, מפה, משימות, פיד סטטוסים, יומן. Windows ו-Linux. בדיקות בטא, בינתיים בחינם.",
    h1a="FleetDesk", h1b="החברה על מסך גדול",
    lead="החברה שנפתחה ב-VecturaBook נפתחת על המחשב: רכבים, נהגים, משימות וסטטוסים בחלון אחד. "
         "הנהגים ממשיכים לעבוד ב-VecturaBook בטלפון. נוצר על ידי נהג עבור נהגים.",
    beta="בדיקות בטא, בינתיים בחינם.", win="הורדה ל-Windows", deb="הורדה ל-Linux", mb="MB",
    under="גרסה {v}. Windows 10 ו-11, 64 סיביות. Debian 12, Ubuntu 22.04 ומעלה.",
    feat_h="מה יש בחלון",
    feats=[("fa-truck", "רכבים", "כל הרכבים ברשימה אחת: נהג, נגרר, המשימה הנוכחית, לאן נוסע והסטטוס האחרון."),
           ("fa-map-location-dot", "מפה", "המיקום האחרון ומסלול הנסיעה של נהגים שמשתפים מיקום עם החברה. רק בזמן עבודה עבור החברה."),
           ("fa-clipboard-list", "משימות", "לקוח, נהג, ראש גרר ונגרר, מטען, מחיר, נקודות ומסמך. המשימה נשלחת לטלפון של הנהג."),
           ("fa-list-check", "פיד סטטוסים", "בדרך, סיים העמסה, בפריקה, בלינה: מי, מתי ואיפה."),
           ("fa-calendar-days", "יומן", "החודש לפי ימים: טיוטות, משימות שנשלחו ומשימות שבוצעו."),
           ("fa-screwdriver-wrench", "טיפולים וטסט", "מועדים לפי תאריך, קילומטרים או שעות מנוע. מה שבאיחור מופיע ראשון.")],
    start_h="איך מתחילים",
    start=["לפתוח חברה ב-VecturaBook בטלפון: «פתח חברה».",
           "להתקין את FleetDesk וללחוץ על «ענן VecturaBook».",
           "להזין את הדוא״ל של חשבון VecturaBook ואת הקוד מהמייל. החלון יזכור את המחשב הזה."],
    net="לניהול החברה נדרש אינטרנט.",
    warn_h="Windows יציג אזהרה",
    warn=["ל-FleetDesk עדיין אין חתימת מפרסם, ולכן Windows לא יודע מי הוציא את הקובץ. בהפעלה הראשונה SmartScreen יציג את החלון «Windows הגן על המחשב שלך».",
          "אם הקובץ הורד מהדף הזה, לחצו על «מידע נוסף» ואז על «הפעל בכל זאת». גם הדפדפן עשוי לשאול אם לשמור את הקובץ.",
          "יש ספק? השוו את ה-SHA-256 של הקובץ לערך שלמטה. אם הוא שונה, אל תפעילו את הקובץ."],
    check="ב-PowerShell:", mac_h="Mac",
    mac="גרסת Mac עדיין לא כאן: היא צריכה חתימה של Apple. בלי החתימה macOS חוסם תוכנה שהורדה מאתר, ואנחנו לא רוצים לבקש מכם לעקוף את ההגנה הזאת.",
    shots_h="צילומי מסך", shots_note="החברה Nordline Logistics, הנהגים, הלקוחות והרכבים שלה בדויים.",
    shots=["רכבים: מי בנסיעה, עם איזה נגרר ולאן", "מפה: מסלול הנסיעה", "משימות: הרשימה וכרטיס המשימה", "פיד סטטוסים: מה עושה כל נהג"],
    ask_h="שאלות", ask="כתבו לנו: "),
}
MAIL = "support@vecturabook.com"
e = html.escape


def button(kind, t, primary):
    name, size, _ = FILES[kind]
    look = "bg-orange-500 hover:bg-orange-600 text-white" if primary else "border-2 border-orange-500 text-orange-600 hover:bg-orange-500 hover:text-gray-900"
    icon = "fa-windows" if kind == "win" else "fa-linux"
    return (f'<a href="{WHERE}{name}" data-fleetdesk="{kind}" class="inline-flex items-center gap-2 {look} font-semibold py-3 px-7 rounded-full transition">'
            f'<i class="fa-brands {icon}" aria-hidden="true"></i> {e(t[kind])} <span dir="ltr">({f"{size / 1e6:.1f}".replace(".", t.get("point", "."))} {t["mb"]})</span></a>')


def body(lang):
    t = T[lang]
    h2 = "text-3xl font-bold text-gray-900 mb-8 pb-2 border-b-2 border-orange-500 inline-block"
    feats = "\n".join(f'''                <div class="pro-card"><h3 class="text-xl font-bold text-gray-900 mb-2"><i class="fa-solid {i} text-orange-500 me-2" aria-hidden="true"></i>{e(n)}</h3><p class="text-gray-700">{e(x)}</p></div>''' for i, n, x in t["feats"])
    shots = "\n".join(f'''            <figure class="pro-shot"><a href="fleetdesk/{lang}-{k}.jpg" target="_blank" rel="noopener"><img src="fleetdesk/{lang}-{k}.jpg" alt="{e(c)}" width="{SHOT[0]}" height="{SHOT[1]}" loading="lazy"></a><figcaption>{e(c)}</figcaption></figure>'''
                      for k, c in enumerate(t["shots"], 1))
    start = "\n".join(f"                <li>{e(x)}</li>" for x in t["start"])
    warn = "\n".join(f'            <p class="text-lg text-gray-700 mb-4">{e(x)}</p>' for x in t["warn"])
    name, _, total = FILES["win"]
    return f'''    <header class="container mx-auto px-6 pt-10 pb-12 text-center">
        <h1 class="text-4xl md:text-6xl font-extrabold text-gray-900 mb-6 tracking-tight">
            <span translate="no">{e(t["h1a"])}</span><br><span class="text-orange-500">{e(t["h1b"])}</span>
        </h1>
        <p class="text-lg md:text-xl text-gray-600 mb-4 max-w-3xl mx-auto">{e(t["lead"])}</p>
        <p class="text-lg text-gray-700 font-semibold mb-8">{e(t["beta"])}</p>
        <div class="flex flex-wrap justify-center gap-3 mb-4">
            {button("win", t, True)}
            {button("deb", t, False)}
        </div>
        <p class="pro-note mx-auto">{e(t["under"].format(v=V))} <a href="#smartscreen" class="text-orange-600 hover:underline">{e(t["warn_h"])}</a></p>
    </header>

    <section class="py-16 border-t border-gray-200">
        <div class="container mx-auto px-6 max-w-5xl">
{month_block(lang, f'h2 class="{h2}"', " " * 12, desk=True)}
        </div>
    </section>

    <section class="bg-white py-16 border-t border-gray-200">
        <div class="container mx-auto px-6 max-w-5xl">
            <h2 class="{h2}">{e(t["shots_h"])}</h2>
            <p class="pro-note mb-8">{e(t["shots_note"])}</p>
            <div class="pro-shots">
{shots}
            </div>
        </div>
    </section>

    <section class="py-16 border-t border-gray-200">
        <div class="container mx-auto px-6 max-w-5xl">
            <h2 class="{h2}">{e(t["feat_h"])}</h2>
            <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
{feats}
            </div>
        </div>
    </section>

    <section class="bg-white py-16 border-t border-gray-200">
        <div class="container mx-auto px-6 max-w-3xl">
            <h2 class="{h2}">{e(t["start_h"])}</h2>
            <ol class="fd-steps text-lg text-gray-700 mb-4">
{start}
            </ol>
            <p class="pro-note">{e(t["net"])}</p>
        </div>
    </section>

    <section id="smartscreen" class="py-16 border-t border-gray-200">
        <div class="container mx-auto px-6 max-w-3xl">
            <h2 class="{h2}">{e(t["warn_h"])}</h2>
{warn}
            <p class="pro-note">{e(t["check"])}</p>
            <pre class="fd-sum" dir="ltr">Get-FileHash {name}
{total}</pre>
        </div>
    </section>

    <section class="bg-white py-16 border-t border-gray-200">
        <div class="container mx-auto px-6 max-w-3xl">
            <h2 class="{h2}">{e(t["mac_h"])}</h2>
            <p class="text-lg text-gray-700 mb-8">{e(t["mac"])}</p>
            <h2 class="{h2}">{e(t["ask_h"])}</h2>
            <p class="text-lg text-gray-700">{e(t["ask"])}<a href="mailto:{MAIL}?subject=FleetDesk" class="text-orange-600 hover:underline">{MAIL}</a></p>
        </div>
    </section>

'''


for lang, (src, name) in PAGES.items():
    s = (SITE / src).read_text(encoding="utf-8")
    t = T[lang]
    old_title = re.search(r"<title>(.*?)</title>", s).group(1)
    old_desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = s.replace(old_title, e(t["title"])).replace(old_desc, e(t["desc"]))
    for pro, desk in PAGES.values():
        s = re.sub(r'(?<=["/])' + re.escape(pro) + r'(?=")', desk, s)
    s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', rf"\g<1>https://vecturabook.com/fleetdesk/{lang}-1.jpg", s)
    s = re.sub(r'(<meta property="og:image:width" content=")\d+', rf"\g<1>{SHOT[0]}", re.sub(r'(<meta property="og:image:height" content=")\d+', rf"\g<1>{SHOT[1]}", s))
    s = s.replace('<link rel="stylesheet" href="pro.css">', '<link rel="stylesheet" href="pro.css">\n    <link rel="stylesheet" href="fleetdesk.css">')
    a, b = s.index("    <header "), s.index("    <footer ")
    (SITE / name).write_text(s[:a] + body(lang) + s[b:], encoding="utf-8")
    print("written", name)

sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
import site_security  # noqa: E402
site_security.apply(SITE)
