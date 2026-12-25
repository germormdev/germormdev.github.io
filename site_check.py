# -*- coding: utf-8 -*-
"""СТОРОЖ ВИТРИНЫ VecturaBook. Только читает, ничего не правит.

Гонять ПОСЛЕ каждой ручной вставки в админку и ПЕРЕД любой правкой витрины.

    python site_check.py                 # боевой сайт + Firestore
    python site_check.py --local .       # страницы из папки (перед пушем)
    python site_check.py --no-firestore  # без обращения к Firestore
    python site_check.py --fs-json F     # история версий из снимка (зубы в bite_site_check.py)
    python site_check.py --released F    # список выпущенного не из дерева CargoLog
    python site_check.py --not-released F  # список не выходивших версий не из этой папки

Номера версий берутся из published_version_names.txt дерева CargoLog (его
дописывает каждый выпуск) — зашитый список молча кончился на 2.3.0 (14.09.2026).
⛔ Номер — ещё не выпуск: отклонённые и пропущенные версии названы в
not_released_versions.txt с причиной, и записи для них сторож не требует.

Выход 0 — всё зелено, 2 — есть красное. Каждая проверка печатает СВОЮ строку:
молчание при беде выглядит как молчание при чистоте, поэтому строки печатаются
всегда, и зелёные тоже.

ПРЕДЕЛ, названный вслух: пустоту, которая возникает в браузере из Firestore,
статическим разбором не поймать. Сторож ловит её с другой стороны — проверяет
сами данные (история версий) и разметку (заголовок без содержимого). Третий
класс дефекта — пустой массив, затирающий контейнер, — закрыт в signin.js
проверкой на length, а не здесь.
"""
import io, json, os, re, subprocess, sys, urllib.request
from html.parser import HTMLParser

BASE_URL = "https://vecturabook.com/"
PAGES = ["index.html", "ru.html", "he.html", "privacy.html", "versions.html"]
LANG_PAGES = ["index.html", "ru.html", "he.html"]
VIDEO = "Bth3gelqPeg"
FS = ("https://firestore.googleapis.com/v1/projects/cargolog-28bdd"
      "/databases/(default)/documents/version_history?pageSize=300&key="
      "AIzaSyBgS40KxwWoSn3vcL_k-m9C__qpIciS3nI")
#: Нижняя граница: эти выпуски были на сайте всегда. Всё новее читается из дерева CargoLog.
FLOOR = ["2.0.0", "2.0.1", "2.1.0", "2.1.1", "2.1.2", "2.1.3", "2.2.0", "2.3.0"]
LANGS = ("en", "ru", "he")
#: Последний выпуск под именем CargoLog; прежние записи истории не переписываются.
RENAMED_AFTER = "2.4.2"
NEW_NAME = "VecturaBook"


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def version_key(v):
    return tuple(int(x) for x in v.split("."))


def released_versions():
    """(версии по возрастанию, откуда взяты или None, если список не прочитан)."""
    # Источник кода — NAS (04.10.2026). Первым — само хранилище VecturaBook.git (master, всегда свежий): рабочий клон
    # CargoLog/work на NAS сам не обновлялся и 14.11.2026 стоял на 2.5.1 — список версий брался оттуда устаревшим
    # (теперь его подтягивает хук post-receive хранилища). Дальше клон NAS, мак (только .git), ПК. CARGOLOG_TREE перекрывает.
    # Место не прочиталось (нет git в PATH, git отказал) — берётся следующее, а не «список не прочитан».
    lines, path = None, arg("--released")
    if path:
        try:
            lines = io.open(path, encoding="utf-8").read().splitlines()
        except OSError:
            lines = None
    env_tree = os.environ.get("CARGOLOG_TREE")
    trees = [env_tree] if env_tree else ["/volume1/Gromoz/VecturaBook/Git/VecturaBook.git", "/volume1/Gromoz/VecturaBook/work",
                                         os.path.expanduser("~/dev/vecturabook"), "F:/VecturaBook"]
    for tree in ([] if path else [t for t in trees if os.path.isdir(t)]):
        path = os.path.join(tree, "published_version_names.txt")
        try:
            lines = io.open(path, encoding="utf-8").read().splitlines()
            break
        except OSError:
            pass
        # 30.10.2026: клон мака ~/dev/vecturabook — только .git (без рабочих файлов) — список читается из master самого git.
        for ref in ("network/master", "origin/master", "master"):
            try:
                out = subprocess.run(["git", "-C", tree, "show", ref + ":published_version_names.txt"],
                                     capture_output=True, timeout=30)
            except (OSError, subprocess.SubprocessError):
                break
            if out.returncode == 0:
                lines, path = out.stdout.decode("utf-8").splitlines(), "%s (git %s)" % (path, ref)
                break
        if lines is not None:
            break
    if lines is None:
        return sorted(FLOOR, key=version_key), None
    named = {l.strip() for l in lines if re.match(r"^\d+\.\d+\.\d+$", l.strip())}
    newer = {v for v in named if version_key(v) >= version_key(FLOOR[0])}
    return sorted(set(FLOOR) | newer, key=version_key), path


def not_released():
    """({версия: причина}, битые строки, откуда или None). Номер есть, версия людям не выходила."""
    path = arg("--not-released") or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "not_released_versions.txt")
    try:
        lines = io.open(path, encoding="utf-8").read().splitlines()
    except OSError:
        return {}, [], None
    found, broken = {}, []
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        version, _, why = line.partition("\t")
        if not re.match(r"^\d+\.\d+\.\d+$", version.strip()) or not why.strip():
            broken.append(line.strip()[:40])
        else:
            found[version.strip()] = why.strip()
    return found, broken, path


NUMBERED, RELEASED_FROM = released_versions()
NOT_RELEASED, NOT_RELEASED_BROKEN, NOT_RELEASED_FROM = not_released()
# Выпущенное = пронумерованное минус не выходившее: разрыв в ряду номеров законен.
RELEASED = [v for v in NUMBERED if v not in NOT_RELEASED]

# Обещания, которых на витрине быть НЕ ДОЛЖНО. Ключ — что именно нарушено.
FORBIDDEN = [
    ("no cloud", "обещание «без облака»"),
    ("без облака", "обещание «без облака»"),
    ("בלי ענן", "обещание «без облака»"),
    ("never leaves your phone", "«данные не покидают телефон»"),
    ("не покидают телефон", "«данные не покидают телефон»"),
    ("לא עוזבים את הטלפון", "«данные не покидают телефон»"),
    ("not uploaded to our servers", "«не уходит на наши серверы»"),
    ("не загружаются на наши серверы", "«не уходит на наши серверы»"),
    ("אינם מועלים לשרתים שלנו", "«не уходит на наши серверы»"),
]

# Как сделана программа (один, руками, с ИИ, командой), на витрине не пишется; что её сделал водитель для водителей — пишется.
# «Фирме нужен интернет» — только «для управления фирмой».
HOW_MADE = ["by one driver", "vecturabook alone", "no team", "with ai", "written by hand", "made by hand", "company needs", "company does<",
            "пишет один", "vecturabook один", "в одиночку", "с ии", "нейросет", "«фирме» нужен", "«фирме» он нужен",
            "נהג אחד", "vecturabook לבד", "בינה מלאכותית", "החברה צריכה אינטרנט", "אינטרנט במשמרת, החברה כן"]
MADE_BY_DRIVER = {"index.html": "by a driver for drivers", "ru.html": "водителем для водителей", "he.html": "על ידי נהג עבור נהגים"}

LOCAL = None
if "--local" in sys.argv:
    LOCAL = sys.argv[sys.argv.index("--local") + 1]
NO_FS = "--no-firestore" in sys.argv

RED = []


def say(ok, line):
    print(("  OK   " if ok else "  КРАСНОЕ ") + line)
    if not ok:
        RED.append(line)


def fetch(page):
    if LOCAL:
        p = os.path.join(LOCAL, page)
        if not os.path.isfile(p):
            return None
        return io.open(p, encoding="utf-8", errors="replace").read()
    try:
        req = urllib.request.Request(BASE_URL + page,
                                     headers={"User-Agent": "cargolog-site-check"})
        return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        return None


class Doc(HTMLParser):
    """Собирает мета, ссылки, iframe и — для проверки пустых разделов —
    последовательность заголовков с текстом, идущим после каждого."""

    HEADS = ("h1", "h2", "h3", "h4")
    SKIP = ("script", "style")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.iframes = {}, [], []
        self.alts = []
        self.stack = []
        self.skip = 0
        self.heads = []          # [(tag, текст заголовка, набранный после текст)]
        self.text = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in self.SKIP:
            self.skip += 1
        elif tag == "meta":
            k = d.get("property") or d.get("name")
            if k == "og:locale:alternate":
                self.alts.append(d.get("content", ""))
            elif k:
                self.meta[k] = d.get("content", "")
        elif tag == "link":
            self.links.append((d.get("rel", ""), d.get("href", "")))
        elif tag == "iframe":
            self.iframes.append(d.get("src", ""))
        elif tag in self.HEADS:
            self.heads.append([tag, "", ""])
            self.stack.append("head")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        elif tag in self.HEADS and self.stack and self.stack[-1] == "head":
            self.stack.pop()

    def handle_data(self, data):
        if self.skip:
            return
        s = data.strip()
        if not s:
            return
        if self.stack and self.stack[-1] == "head" and self.heads:
            self.heads[-1][1] += s
        elif self.heads:
            self.heads[-1][2] += s + " "
        self.text.append(s)

    def visible(self):
        """Видимый текст: без script/style и БЕЗ КОММЕНТАТИВ разметки.
        Проверять сырой HTML нельзя — русские комментарии в коде содержат
        слово «без облака», и сторож краснел на собственных пояснениях."""
        return " ".join(self.text)

    def empty_heads(self):
        """Заголовок пуст, только если до следующего заголовка ТОГО ЖЕ ИЛИ
        ВЫШЕ уровня нет ни текста, ни вложенного подзаголовка. Раздел, чьё
        содержимое — карточки со своими h4, пустым НЕ считается."""
        lvl = lambda t: int(t[1])
        out = []
        for i, (tag, title, tail) in enumerate(self.heads):
            if not title:
                continue
            if tail.strip():
                continue
            has_sub = False
            for tag2, _t2, _x2 in self.heads[i + 1:]:
                if lvl(tag2) <= lvl(tag):
                    break
                has_sub = True
                break
            if not has_sub:
                out.append(title[:42])
        return out


def parse(html):
    d = Doc()
    d.feed(html)
    return d


class Cut(HTMLParser):
    """Режет документ на куски по заголовкам и считает в каждом блочные узлы.

    Если заданы языковые секции (<section class="lang" id=...>), куски и текст копятся
    ВНУТРИ своей секции: политика — один файл на три языка, и счёт по файлу не видел,
    что абзац лежит не в своём языке (German нашёл глазами 13.09.2026).
    """

    COUNTED = ("p", "li", "div", "a", "img", "iframe", "h3")

    def __init__(self, heads, by_section):
        super().__init__(convert_charrefs=True)
        self.heads, self.by_section = heads, by_section
        self.sec, self.depth = (None if by_section else "page"), 0
        self.parts = {} if by_section else {"page": []}
        self.texts = {} if by_section else {"page": []}
        self.cur, self.level, self.buf = None, None, ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.by_section and tag == "section":
            if "lang" in (a.get("class") or "").split() and self.sec is None:
                self.sec, self.depth = a.get("id"), 1
                self.parts[self.sec], self.texts[self.sec], self.cur = [], [], None
            elif self.sec is not None:
                self.depth += 1
            return
        if self.sec is None:
            return
        if tag in self.heads:
            self.level, self.buf = tag, ""
        elif self.cur is not None and tag in self.COUNTED:
            self.cur[tag] += 1

    def handle_startendtag(self, tag, attrs):
        if self.sec is not None and self.cur is not None and tag in self.COUNTED:
            self.cur[tag] += 1

    def handle_endtag(self, tag):
        if self.by_section and tag == "section" and self.sec is not None:
            self.depth -= 1
            if self.depth == 0:
                self.sec, self.cur = None, None
            return
        if self.sec is not None and tag == self.level:
            self.cur = {t: 0 for t in self.COUNTED}
            self.parts[self.sec].append((" ".join(self.buf.split()), self.cur))
            self.level = None

    def handle_data(self, data):
        if self.sec is None:
            return
        if self.level:
            self.buf += data
        self.texts[self.sec].append(data)


def cut(html, heads, by_section):
    c = Cut(heads, by_section)
    c.feed(html)
    return c


def shape(parts):
    """Форма куска без слов: число разделов и узлы в каждом. Слова у языков разные, форма — одна."""
    return [tuple(sorted(counts.items())) for _title, counts in parts]


def first_mismatch(shapes):
    """(номер раздела с 1, {язык: счёт}) первого расхождения формы или None."""
    langs = list(shapes)
    if len({len(shapes[l]) for l in langs}) > 1:
        return 0, {l: len(shapes[l]) for l in langs}
    for i in range(len(shapes[langs[0]])):
        if len({shapes[l][i] for l in langs}) > 1:
            return i + 1, {l: dict(shapes[l][i]) for l in langs}
    return None


print("=" * 74)
print("СТОРОЖ ВИТРИНЫ — источник: %s" % (("папка " + LOCAL) if LOCAL else BASE_URL))
print("=" * 74)

docs, RAW = {}, {}
print("\n[1] страницы доступны")
for p in PAGES:
    h = fetch(p)
    RAW[p] = h          # сырой текст нужен проверкам РАЗМЕТКИ (счётчик, gtag)
    docs[p] = parse(h) if h else None
    say(h is not None, "%s %s" % (p, "получена" if h else "НЕ ПОЛУЧЕНА"))

print("\n[2] og и canonical на всех пяти страницах")
for p in PAGES:
    d = docs.get(p)
    if not d:
        say(False, "%s — страницы нет, проверить нечем" % p)
        continue
    need = ["og:title", "og:description", "og:image", "og:url", "og:locale"]
    miss = [k for k in need if k not in d.meta]
    canon = [h for r, h in d.links if r == "canonical"]
    desc = d.meta.get("description", "")
    ok = not miss and len(canon) == 1 and bool(desc)
    say(ok, "%s og:%s canonical:%d description:%d зн."
        % (p, ("все" if not miss else "НЕТ " + ",".join(miss)), len(canon), len(desc)))

print("\n[3] og:locale:alternate — обе чужие локали на языковых страницах")
EXP = {"index.html": {"ru_RU", "he_IL"}, "ru.html": {"en_US", "he_IL"},
       "he.html": {"en_US", "ru_RU"}}
for p, need in EXP.items():
    d = docs.get(p)
    got = set(d.alts) if d else set()
    say(got == need, "%s alternate: %s" % (p, ",".join(sorted(got)) or "НЕТ"))

print("\n[4] ролик %s жив на трёх языках" % VIDEO)
for p in LANG_PAGES:
    d = docs.get(p)
    hits = [s for s in (d.iframes if d else []) if VIDEO in s]
    ok = len(hits) == 1 and all("youtube-nocookie" in s for s in hits)
    say(ok, "%s iframe с роликом: %d%s"
        % (p, len(hits), "" if ok else "  <- ролик пропал или не nocookie"))

print("\n[4.1] рекламный ролик наверху главной на трёх языках, файлы на самом сайте (27.10.2026)")
PROMO_LANG = {"index.html": "en", "ru.html": "ru", "he.html": "he"}
for p, lang in PROMO_LANG.items():
    raw = RAW.get(p) or ""
    miss = [w for w in ('data-promo="%s"' % lang, 'src="promo.js"', 'href="promo.css"',
                        'poster="video/promo-%s.jpg"' % lang) if raw.count(w) != 1]
    nav_end = raw.find("</nav>")
    # Первый тег после шапки (комментарии не в счёт) — сам блок ролика, а не заголовок страницы.
    after = re.sub(r"<!--.*?-->", "", raw[nav_end + 6:], flags=re.S).lstrip() if nav_end >= 0 else ""
    first = after.startswith('<section class="promo"')
    ok = not miss and first
    say(ok, "%s блок ролика %s%s" % (p, lang, "" if ok else "  <- " + (
        "нет/не один: " + ", ".join(miss) if miss else "не первым под шапкой")))


def exists(path):
    if LOCAL:
        full = os.path.join(LOCAL, path)
        return os.path.isfile(full) and os.path.getsize(full) > 0
    try:
        req = urllib.request.Request(BASE_URL + path, method="HEAD",
                                     headers={"User-Agent": "cargolog-site-check"})
        return urllib.request.urlopen(req, timeout=30).status == 200
    except Exception:
        return False


def head_bytes(path, n=4 << 20):
    # Начало файла: заголовок ролика лежит в начале (+faststart), весь ролик не качаем.
    if LOCAL:
        full = os.path.join(LOCAL, path)
        if not os.path.isfile(full):
            return b""
        with open(full, "rb") as f:
            return f.read(n)
    try:
        req = urllib.request.Request(BASE_URL + path, headers={"User-Agent": "cargolog-site-check",
                                                               "Range": "bytes=0-%d" % (n - 1)})
        return urllib.request.urlopen(req, timeout=60).read()
    except Exception:
        return b""


def audio_codec(data):
    # Звук в MP4 — запись esds: objectTypeIndication 0x40 = AAC, 0x69/0x6B = MP3. Нет esds — звука нет.
    i = data.find(b"esds")
    if i < 0:
        return "нет звука"
    p = i + 8                                   # имя + версия/флаги

    def desc(p, tag):
        if p >= len(data) or data[p] != tag:
            return None
        p += 1
        for _ in range(4):                      # длина — до четырёх байт со старшим битом «дальше»
            b = data[p]; p += 1
            if not b & 0x80:
                break
        return p
    p = desc(p, 0x03)
    if p is None:
        return "?"
    flags = data[p + 2]; p += 3                 # ES_ID + флаги
    if flags & 0x80: p += 2
    if flags & 0x40: p += 1 + data[p]
    if flags & 0x20: p += 2
    p = desc(p, 0x04)
    if p is None:
        return "?"
    return {0x40: "AAC", 0x66: "AAC", 0x67: "AAC", 0x68: "AAC", 0x69: "MP3", 0x6B: "MP3"}.get(data[p], "0x%02X" % data[p])


for lang in ("ru", "he", "en"):
    # Один файл на язык — MP4 со звуком AAC (German 27.10.2026). MOV для Safari больше не нужен:
    # AAC в MP4 плеер Apple слышит, а прежний MP3 в MP4 играл немо.
    gone = [f for f in ("video/promo-%s.mp4" % lang, "video/promo-%s.jpg" % lang) if not exists(f)]
    say(not gone, "ролик %s: %s" % (lang, "файл и обложка на месте" if not gone else "НЕТ " + ", ".join(gone)))
    if not gone:
        codec = audio_codec(head_bytes("video/promo-%s.mp4" % lang))
        say(codec == "AAC", "ролик %s: звук %s%s" % (lang, codec, "" if codec == "AAC" else
                                                     "  <- нужен AAC: иначе Safari и iPhone играют немо"))
for f in ("promo.js", "promo.css"):
    say(exists(f), "%s %s" % (f, "на месте" if exists(f) else "НЕТ"))
# Вкладок языка над роликом нет (German 27.10.2026): выбранная вкладка возвращалась кнопкой «Назад»
# из памяти браузера, и на английской странице шёл ролик на иврите. Язык ролика = язык страницы.
def promo_js():
    if LOCAL:
        full = os.path.join(LOCAL, "promo.js")
        return io.open(full, encoding="utf-8").read() if os.path.isfile(full) else ""
    return fetch("promo.js") or ""
tabbed = [n for n, txt in [("promo.js", promo_js())] + [(p, RAW.get(p) or "") for p in PROMO_LANG]
          if "promo-tab" in txt]
say(not tabbed, "вкладок языка у ролика %s" % ("нет" if not tabbed else "ВЕРНУЛИСЬ: " + ", ".join(tabbed)))
# MOV с сайта убран (27.10.2026): ветка, отдающая Safari .mov, увела бы его на пустой адрес.
js = promo_js()
mov = [w for w in (".mov", "quicktime") if w in js]
say(not mov, "promo.js отдаёт всем MP4%s" % ("" if not mov else "  <- ищет MOV: " + ", ".join(mov)))

print("\n[4.2] значок App Store: официальный значок Apple первым в ряду магазинов, скрыт до выхода (08.11.2026)")
# Правила Apple: значок как есть (файл с Apple Marketing Tools), чёрный при других магазинах, первым в ряду,
# высота не меньше 40 px. Скрытие («hidden») снимает сторож NAS tools/appstore-badge-keeper.py — руками не трогать.
import hashlib
APPLE_BADGE = {  # sha256 файлов с toolbox.marketingtools.apple.com (download-on-the-app-store/black), 08.11.2026
    "en": "a26fc5b38380272c92e9019a2eb8b45542a66814b3e2b203772db8904b9fb99f",
    "ru": "27f35c64f2a984ecb4546982889d5514a46666b7aba55909d052e4036862e725",
    "he": "e0ed003efa194a29a51b70222ed5b3cce84c6192c08b3409c418f4ff212c195f"}
for p, lang in PROMO_LANG.items():
    raw = RAW.get(p) or ""
    m = re.search(r'<a data-appstore-badge( hidden)? href="https://apps\.apple\.com/app/id6830076619"[^>]*>\s*'
                  r'<img src="(badges/app-store-%s\.svg)"[^>]*height:(\d+)px' % lang, raw)
    play = raw.find("play.google.com/store/apps/details")
    bad = []
    if raw.count("data-appstore-badge") != 1 or not m:
        bad.append("нет значка или не один")
    else:
        if int(m.group(3)) < 40:
            bad.append("ниже 40 px")
        if play >= 0 and m.start() > play:
            bad.append("не первым в ряду (Apple: App Store первым)")
        if not exists(m.group(2)):
            bad.append("нет файла " + m.group(2))
        elif hashlib.sha256((fetch(m.group(2)) or "").encode("utf-8")).hexdigest() != APPLE_BADGE[lang]:
            bad.append("файл значка не тот, что дал Apple (правка значка запрещена правилами Apple)")
    say(not bad, "%s значок App Store %s: %s" % (p, lang, ("  <- " + "; ".join(bad)) if bad else
                                                ("скрыт (ждёт выхода в App Store)" if m.group(1) else "показан")))

print("\n[4.3] «Возможности VecturaBook» PDF: кнопка на языке страницы, все 29 файлов на месте (12.11.2026)")
# Список языков — один, в features-pdf.js (как у справки). Ссылка без скрипта ведёт на язык страницы.
fjs = (io.open(os.path.join(LOCAL, "features-pdf.js"), encoding="utf-8").read()
       if LOCAL and os.path.isfile(os.path.join(LOCAL, "features-pdf.js")) else (fetch("features-pdf.js") or ""))
codes = re.findall(r'"([a-z]{2})": "', fjs[fjs.find("NAMES"):fjs.find("};", fjs.find("NAMES"))]) if "NAMES" in fjs else []
say(len(codes) == 29, "features-pdf.js: языков %d%s" % (len(codes), "" if len(codes) == 29 else "  <- нужно 29"))
gone = [c for c in codes if not exists("features/VecturaBook-%s.pdf" % c)]
say(codes and not gone, "PDF на месте: %d из %d%s" % (len(codes) - len(gone), len(codes),
                                                    ("  <- НЕТ " + ", ".join(gone)) if gone else ""))
for p, lang in PROMO_LANG.items():
    raw = RAW.get(p) or ""
    m = re.search(r'data-features-pdf="([a-z]{2})"', raw)
    link = re.search(r'<a href="(features/VecturaBook-([a-z]{2})\.pdf)"[^>]*\bdownload\b', raw)
    bad = []
    if raw.count("data-features-pdf=") != 1 or not m:
        bad.append("нет блока или не один")
    elif m.group(1) != lang:
        bad.append("язык блока %s, а страница %s" % (m.group(1), lang))
    if not link or link.group(2) != lang:
        bad.append("кнопка не на язык страницы")
    if raw.count('src="features-pdf.js"') != 1:
        bad.append("features-pdf.js подключён не один раз")
    say(not bad, "%s кнопка PDF %s%s" % (p, lang, ("  <- " + "; ".join(bad)) if bad else ""))

print("\n[4.4] раздел «Автопарк» (2.8.2): один на странице, язык страницы, цены 15/12/10 и суммы за срок, почта support@, без RuStore на иврите (18.11.2026)")
# Источник раздела — fleet_section.py; руками между метками fleet:begin/fleet:end не правят.
for p, lang in PROMO_LANG.items():
    raw = RAW.get(p) or ""
    m = re.search(r"<!-- fleet:begin.*?<!-- fleet:end -->", raw, re.S)
    bad = []
    if raw.count("data-fleet=") != 1 or not m:
        bad.append("нет раздела или не один")
    else:
        sec = m.group(0)
        if 'data-fleet="%s"' % lang not in sec:
            bad.append("язык раздела не %s" % lang)
        cells = re.findall(r'<td class="[^"]*font-bold[^"]*" data-eur="(\d+)">', sec)
        if cells != ["15", "12", "10"]:
            bad.append("цена за машину %s, а нужно 15/12/10" % "/".join(cells))
        # сумма за срок в скобках (German 18.11.2026): машина 72/120, пакеты 216/360, 360/600, 720/1200
        totals = re.findall(r'data-eur-total="(\d+)"', sec)
        if totals != ["72", "120", "216", "360", "360", "600", "720", "1200"]:
            bad.append("суммы за срок %s" % "/".join(totals))
        if lang == "he" and "rustore" in sec.lower():
            bad.append("RuStore в ивритском тексте")
        if "my.vecturabook.com" not in sec or "support@vecturabook.com" not in sec:
            bad.append("нет программы онлайн или почты")
    say(not bad, "%s автопарк %s%s" % (p, lang, ("  <- " + "; ".join(bad)) if bad else ""))

print("\n[4.5] руководство автопарка для компании: на главной (раздел «Автопарк») и на странице Pro — страница справки и PDF языка страницы, оба живые (German 28.11.2026)")
# Адреса — site_links.fleet_guide; страницу и PDF собирает tools/help/build_site.py дерева программы (GUIDES).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_links import fleet_guide


def live_pdf(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cargolog-site-check", "Range": "bytes=0-7"})
        r = urllib.request.urlopen(req, timeout=30)
        return r.read(8)[:5] == b"%PDF-"
    except Exception:
        return False


def live_page(url, lang):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cargolog-site-check"})
        t = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        return ('lang="%s"' % lang) in t and fleet_guide(lang)[1].rsplit("/", 1)[1] in t
    except Exception:
        return False


GUIDE_PAGES = {"index.html": "en", "ru.html": "ru", "he.html": "he", "pro.html": "en", "pro-ru.html": "ru", "pro-he.html": "he"}
alive = {}
for p, lang in GUIDE_PAGES.items():
    raw = RAW.get(p) if p in RAW else fetch(p)
    page_url, pdf_url = fleet_guide(lang)
    bad = []
    if raw is None:
        bad.append("страница не прочитана")
    else:
        if raw.count('href="%s"' % page_url) != 1:
            bad.append("ссылка на страницу руководства %s не одна" % lang)
        if raw.count('href="%s"' % pdf_url) != 1:
            bad.append("ссылка на PDF %s не одна" % lang)
        if p in PROMO_LANG and page_url not in (re.search(r"<!-- fleet:begin.*?<!-- fleet:end -->", raw, re.S) or re.match("", "")).group(0):
            bad.append("ссылка не в разделе «Автопарк»")
    if NO_FS:
        bad_live = []
    else:
        if lang not in alive:
            alive[lang] = (live_page(page_url, lang), live_pdf(pdf_url))
        bad_live = [w for w, okk in zip(("страница справки не живая", "PDF не живой"), alive[lang]) if not okk]
    say(not bad and not bad_live, "%s руководство %s%s" % (p, lang, ("  <- " + "; ".join(bad + bad_live)) if bad or bad_live else ""))

print("\n[4.6] iPhone вышел (App Store 2.8.1, 14.11.2026): ни «iPhone скоро», ни скрытого значка App Store; в «Дорожной карте» App Store среди готового (German 28.11.2026)")
IPHONE_SOON = re.compile(r"iPhone[^<]{0,40}(coming soon|скоро|בקרוב)", re.I)
for p, lang in PROMO_LANG.items():
    raw = RAW.get(p) or ""
    bad = []
    if IPHONE_SOON.search(raw):
        bad.append("вернулось iPhone «скоро»")
    if "data-appstore-badge hidden" in raw:
        bad.append("значок App Store скрыт")
    road = raw[raw.find('id="roadmap"'):][:6000] if 'id="roadmap"' in raw else ""
    if "App Store</li>" not in road:
        bad.append("в «Дорожной карте» нет строки про App Store")
    if "fa-flask" in road:
        bad.append("в «Дорожной карте» вернулась колонка «в тестировании»")
    say(not bad, "%s iPhone %s%s" % (p, lang, ("  <- " + "; ".join(bad)) if bad else ": App Store, без «скоро»"))

print("\n[4.7] бесплатность: плашка «журнал водителя бесплатный, платное — только автопарк» в первом экране (до кнопок магазинов) и у цен автопарка (German 28.11.2026)")
for p, lang in PROMO_LANG.items():
    raw = RAW.get(p) or ""
    bad = []
    notes = [m.start() for m in re.finditer(r"data-free-note", raw)]
    store = raw.find("data-appstore-badge href")
    fleet = re.search(r"<!-- fleet:begin.*?<!-- fleet:end -->", raw, re.S)
    if len(notes) != 2:
        bad.append("плашек %d, нужно 2" % len(notes))
    if not notes or store < 0 or notes[0] > store:
        bad.append("нет плашки в первом экране (до кнопок магазинов)")
    if not fleet or "data-free-note" not in fleet.group(0):
        bad.append("нет плашки у цен автопарка")
    say(not bad, "%s бесплатность %s%s" % (p, lang, ("  <- " + "; ".join(bad)) if bad else ": первый экран и цены"))

print("\n[4.8] Pro: два варианта сервера — своя инфраструктура или облачный сервер под нашим управлением; «не в чужом облаке» не вернулось (German 28.11.2026)")
PRO_CLOUD = {"pro.html": ("cloud server we", "someone else's cloud"), "pro-ru.html": ("облачном сервере", "чужом облаке"),
             "pro-he.html": ("שרת בענן", "בענן של מישהו")}
for p, (must, banned) in PRO_CLOUD.items():
    raw = fetch(p) or ""
    bad = []
    if raw.count(must) < 2:
        bad.append("облачный вариант назван не в описании и карточке «%s»" % must)
    if banned in raw:
        bad.append("вернулось «%s»" % banned)
    say(not bad, "%s сервер%s" % (p, ("  <- " + "; ".join(bad)) if bad else ": своя инфраструктура или наш облачный"))

print("\n[4.10] FleetDesk: три языка, одна версия, ссылки на файлы живы и той же длины, про предупреждение Windows сказано, снимки на месте (German 25.12.2026)")
DESK = {"fleetdesk.html": ("en", "Run anyway"), "fleetdesk-ru.html": ("ru", "Выполнить в любом случае"), "fleetdesk-he.html": ("he", "הפעל בכל זאת")}
desk_seen = set()
for p, (lang, warn) in DESK.items():
    raw = fetch(p) or ""
    links = re.findall(r'href="(https://fleet\.vecturabook\.com/download/[^"]+)"', raw)
    vers = set(re.findall(r"\d+\.\d+\.\d+", " ".join(links)))
    desk_seen.add(tuple(links))
    bad = []
    if 'lang="%s"' % lang not in raw: bad.append("язык страницы не %s" % lang)
    if len(links) != 2 or len(vers) != 1: bad.append("ссылок %d, версий %s" % (len(links), sorted(vers)))
    if "SmartScreen" not in raw or warn not in raw: bad.append("не сказано про предупреждение Windows")
    sizes = re.findall(r"\((\d+([.,])\d+) (?:MB|МБ)\)", raw)
    if len(sizes) != 2 or {x[1] for x in sizes} != {"," if lang == "ru" else "."}: bad.append("размеры %s" % [x[0] for x in sizes])
    if len(re.findall(r'src="fleetdesk/%s-\d\.jpg"' % lang, raw)) != 4: bad.append("снимков не четыре")
    found = [a for a in HOW_MADE if re.search(r"(?<!\w)" + re.escape(a), raw.lower())]
    if found: bad.append("как сделана программа: " + ", ".join(found))
    say(not bad, "%s%s" % (p, ("  <- " + "; ".join(bad)) if bad else ": на месте"))
say(len(desk_seen) == 1, "ссылки на трёх языках одни и те же")
for url in sorted({u for links in desk_seen for u in links}):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers={"User-Agent": "site-check"}), timeout=30) as r:
            size = int(r.headers.get("Content-Length") or 0)
        say(size > 5_000_000, "%s отдаётся, %d байт" % (url.rsplit("/", 1)[1], size))
    except Exception as x:
        say(False, "%s не отдаётся: %s" % (url.rsplit("/", 1)[1], x))

print("\n[4.9] безопасность страниц: одна политика CSP (tools/site_security.py), чужих скриптов нет (Tailwind — свой tailwind.css, EmailJS снят), чужие стили с SRI, встроенного кода нет, у каждого класса есть правило (аудит, German 28.11.2026)")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
import site_security
SEC_PAGES = PAGES + ["pro.html", "pro-ru.html", "pro-he.html"] + list(DESK)
if LOCAL:
    SEC_PAGES = sorted(set(SEC_PAGES) | {f for f in os.listdir(LOCAL) if f.endswith(".html")})
sec_bad = site_security.check(None, fetch, SEC_PAGES)
for p in SEC_PAGES:
    mine = [b for b in sec_bad if b.startswith(p + ":")]
    say(not mine, "%s%s" % (p, ("  <- " + "; ".join(m[len(p) + 2:] for m in mine)) if mine else ": политика на месте, всё своё или с SRI"))

print("\n[5] нет обещаний, что данные или местоположение не уходят")
for p in PAGES:
    d = docs.get(p)
    if not d:
        continue
    low = d.visible().lower()
    found = sorted({why for w, why in FORBIDDEN if w.lower() in low})
    say(not found, "%s %s" % (p, "чисто" if not found else "ВЕРНУЛОСЬ: " + "; ".join(found)))

print("\n[5.1] мёртвых адресов нет: сайт на vecturabook.com, телеграм t.me/VecturaBook (15.09.2026)")
DEAD_ADDRESSES = ["germormdev.github.io", "TripLog_app"]
for p in PAGES:
    raw = RAW.get(p)
    if raw is None:
        continue
    found = [a for a in DEAD_ADDRESSES if a.lower() in raw.lower()]
    say(not found, "%s %s" % (p, "чисто" if not found else "МЁРТВЫЙ АДРЕС: " + ", ".join(found)))

print("\n[5.2] не написано, как сделана программа; «сделано водителем для водителей» на месте; про интернет — «для управления фирмой» (German 23.12.2026)")
for p in PAGES:
    raw = RAW.get(p)
    if raw is None:
        continue
    found = [a for a in HOW_MADE if re.search(r"(?<!\w)" + re.escape(a), raw.lower())]
    say(not found, "%s %s" % (p, "чисто" if not found else "ЛИШНЕЕ: " + "; ".join(found)))
    want = MADE_BY_DRIVER.get(p)
    if want:
        say(want in raw.lower(), "%s «%s» %s" % (p, want, "есть" if want in raw.lower() else "ПРОПАЛО"))

print("\n[6] ни одного заголовка без содержимого")
for p in PAGES:
    d = docs.get(p)
    if not d:
        continue
    empty = d.empty_heads()
    say(not empty, "%s пустых заголовков: %d%s"
        % (p, len(empty), "" if not empty else "  -> " + " | ".join(empty)))

print("\n[7] счётчика посещений на витрине НЕТ ни на одном языке")
COUNTER_MARKS = ["visit-counter", "admin-visit-stats"]
COUNTER_WORDS = ["visits", "посещен", "ביקורים"]
for p in LANG_PAGES:
    raw = RAW.get(p)
    d = docs.get(p)
    if raw is None or d is None:
        say(False, "%s — страницы нет, проверить нечем" % p)
        continue
    marks = [m for m in COUNTER_MARKS if m in raw]
    words = [w for w in COUNTER_WORDS if w in d.visible().lower()]
    ok = not marks and not words
    say(ok, "%s разметка: %s, подписи: %s"
        % (p, ",".join(marks) or "нет", ",".join(words) or "нет"))

print("\n[8] абзац про аналитику стоит в политике на ВСЕХ трёх языках")
POLICY_MARKS = [("en", "Google Analytics to count visits"),
                ("ru", "чтобы считать посещения"),
                ("he", "כדי לספור ביקורים")]
praw = RAW.get("privacy.html")
if praw is None:
    say(False, "privacy.html не получена")
else:
    # ⛔ ПО СЕКЦИЯМ, А НЕ ПО ФАЙЛУ: ровно на счёте по файлу все три перевода однажды
    # лежали в английской секции, а сторож отвечал «3 из 3».
    secs = {s: " ".join(" ".join(t).split()) for s, t in cut(praw, ("h2",), True).texts.items()}
    miss = [lang for lang, m in POLICY_MARKS if secs.get(lang, "").count(m) != 1]
    stray = ["%s в секции %s" % (lang, s) for lang, m in POLICY_MARKS for s in secs if s != lang and m in secs[s]]
    say(not miss and not stray, "языков с абзацем в СВОЕЙ секции: %d из 3%s%s"
        % (3 - len(miss), "" if not miss else "  НЕТ: " + ", ".join(miss),
           "" if not stray else "  ЧУЖОЕ МЕСТО: " + ", ".join(stray)))

print("\n[8.1] политика: языковые секции одной формы — разделы и узлы в каждом")
if praw is None:
    say(False, "privacy.html не получена")
else:
    parts = cut(praw, ("h2",), True).parts
    missing = [l for l in LANGS if l not in parts]
    if missing:
        say(False, "нет языковых секций: %s" % ", ".join(missing))
    else:
        bad = first_mismatch({l: shape(parts[l]) for l in LANGS})
        say(bad is None, "разделов: %s%s" % (
            " · ".join("%s=%d" % (l, len(parts[l])) for l in LANGS),
            "" if bad is None else "  РАЗЪЕХАЛОСЬ в разделе %d: %s" % bad))

print("\n[8.2] языковые страницы одной формы — разделы и узлы в каждом")
page_parts = {}
for lang, p in zip(LANGS, LANG_PAGES):
    raw = RAW.get(p)
    if raw is not None:
        page_parts[lang] = cut(raw, ("h1", "h2"), False).parts["page"]
if len(page_parts) < 3:
    say(False, "языковых страниц получено %d из 3" % len(page_parts))
else:
    bad = first_mismatch({l: shape(page_parts[l]) for l in LANGS})
    say(bad is None, "разделов: %s%s" % (
        " · ".join("%s=%d" % (l, len(page_parts[l])) for l in LANGS),
        "" if bad is None else "  РАЗЪЕХАЛОСЬ в разделе %d: %s" % bad))

print("\n[9] шапки не наезжают сами на себя на узком экране")
if not LOCAL:
    say(True, "ПРОПУЩЕНО: геометрию можно снять только с --local (нужен один origin "
              "для iframe). Это не зелёное, это «не проверялось».")
elif "--no-geometry" in sys.argv:
    say(True, "ПРОПУЩЕНО по флагу --no-geometry (зубы разметки). Это не зелёное, это «не проверялось».")
else:
    import head_geometry
    _here = os.path.abspath(LOCAL)
    _cwd = os.getcwd()
    try:
        rows, why = head_geometry.run(_here)
    finally:
        os.chdir(_cwd)
    if rows is None:
        say(True, "ПРОПУЩЕНО: %s. Это не зелёное, это «не проверялось»." % why)
    else:
        bad = [r for r in rows if r[2]]
        say(not bad, "проверено %d сочетаний страница×ширина, с бедой: %d"
            % (len(rows), len(bad)))
        for page, width, trouble in bad:
            say(False, "   %s @ %s — %s" % (page, width, trouble))

print("\n[10] gtag подключён на всех пяти страницах и РОВНО ОДИН раз")
for p in PAGES:
    raw = RAW.get(p)
    if raw is None:
        say(False, "%s — страницы нет" % p)
        continue
    n_tag = raw.count('src="analytics.js"')
    n_inline = raw.count("googletagmanager.com/gtag/js")
    ok = n_tag == 1 and n_inline == 0
    say(ok, "%s analytics.js: %d, встроенных копий gtag: %d%s"
        % (p, n_tag, n_inline, "" if ok else "  <- должно быть 1 и 0"))

if NO_FS:
    print("\n[11-12] Firestore пропущен по флагу --no-firestore")
else:
    print("\n[11] история версий: все выпущенные на месте, номера целы, языки полные")
    say(RELEASED_FROM is not None,
        "список выпущенного: %s — %d версий, свежая %s" % (RELEASED_FROM, len(RELEASED), RELEASED[-1])
        if RELEASED_FROM else "список выпущенного НЕ ПРОЧИТАН (published_version_names.txt дерева "
        "CargoLog или --released) — версии новее %s сторож не видит" % FLOOR[-1])
    say(NOT_RELEASED_FROM is not None and not NOT_RELEASED_BROKEN,
        "не выходившие версии: %s — %s%s" % (
            NOT_RELEASED_FROM, ", ".join(sorted(NOT_RELEASED, key=version_key)) or "нет",
            "" if not NOT_RELEASED_BROKEN else "  СТРОКИ БЕЗ ВЕРСИИ ИЛИ ПРИЧИНЫ: " + "; ".join(NOT_RELEASED_BROKEN))
        if NOT_RELEASED_FROM else "список не выходивших версий НЕ ПРОЧИТАН (not_released_versions.txt)")
    snapshot = arg("--fs-json")
    try:
        if snapshot:
            vh = json.loads(io.open(snapshot, encoding="utf-8").read()).get("documents", [])
        else:
            vh, token = [], ""
            while True:
                page = json.loads(urllib.request.urlopen(
                    FS + ("&pageToken=" + token if token else ""), timeout=30).read().decode())
                vh += page.get("documents", [])
                token = page.get("nextPageToken", "")
                if not token:
                    break
    except Exception as e:
        vh = None
        say(False, "Firestore недоступен: %s" % str(e)[:70])
    if vh is not None:
        site = {}
        broken = []
        SEM = re.compile(r"^\d+\.\d+\.\d+$")
        LEG = re.compile(r"^v?\d+\.\d+(\.\d+)?$")
        for doc in vh:
            f = doc.get("fields", {})
            v = (f.get("version", {}).get("stringValue") or "").strip()
            loc = (f.get("locale", {}).get("stringValue") or "").strip()
            site.setdefault(v, set()).add(loc)
            if not SEM.match(v) and not LEG.match(v):
                broken.append(v)
        miss = [v for v in RELEASED if v not in site]
        say(not miss, "выпущенных версий на сайте: %d из %d%s"
            % (len(RELEASED) - len(miss), len(RELEASED),
               "" if not miss else "  НЕТ: " + ", ".join(miss)))
        ghost = sorted((v for v in NOT_RELEASED if v in site), key=version_key)
        say(not ghost, "записей о не выходивших версиях: %d%s"
            % (len(ghost), "" if not ghost else "  -> " + ", ".join(ghost)))
        say(not broken, "битых номеров: %d%s"
            % (len(broken), "" if not broken else "  -> " + ", ".join(sorted(set(broken)))))
        lack = ["%s(%s)" % (v, ",".join(sorted({"en", "ru", "he"} - site[v])))
                for v in RELEASED if v in site and {"en", "ru", "he"} - site[v]]
        say(not lack, "неполный набор языков: %d%s"
            % (len(lack), "" if not lack else "  -> " + ", ".join(lack)))

        print("\n[11.1] записи после переименования начинаются именем %s" % NEW_NAME)
        # Анонс в Телеграм публикует поле changes как есть — старое имя в новой записи уйдёт людям.
        late = []
        for doc in vh:
            f = doc.get("fields", {})
            v = (f.get("version", {}).get("stringValue") or "").strip()
            if SEM.match(v) and version_key(v) > version_key(RENAMED_AFTER):
                head = (f.get("changes", {}).get("stringValue") or "").lstrip()
                if not head.startswith(NEW_NAME):
                    late.append("%s(%s): %s" % (v, (f.get("locale", {}).get("stringValue") or "?"),
                                                head.split("\n")[0][:40]))
        say(not late, "записей новее %s не с %s: %d%s"
            % (RENAMED_AFTER, NEW_NAME, len(late), "" if not late else "  -> " + "; ".join(sorted(late))))

        print("\n[12] «What's New» не пуст — свежая версия есть на всех трёх языках")
        newest = RELEASED[-1]
        have = site.get(newest, set())
        say({"en", "ru", "he"} <= have,
            "%s: языки %s" % (newest, ",".join(sorted(have)) or "НЕТ НИ ОДНОГО"))

print("\n" + "=" * 74)
if RED:
    print("КРАСНОЕ: %d" % len(RED))
    for r in RED:
        print("   - %s" % r)
    sys.exit(2)
print("ВСЁ ЗЕЛЕНО")
sys.exit(0)
