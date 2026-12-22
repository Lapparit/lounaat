"""
Viikkojen, päivämäärien ja sulkuaikojen päättely ravintoloiden teksteistä.

Sivusto saa näyttää ruokalistan vain sille viikolle, jolle se on tehty.
Tämä moduuli kertoo mille viikolle lista kuuluu, ja tunnistaa ilmoitukset
kuten "Suljettu 23.12.–6.1.". Viikko esitetään aina maanantain
päivämääränä ("2026-12-21").

Tässä tiedostossa ei tehdä verkkopyyntöjä, joten kaiken voi testata.
"""

import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

AIKAVYOHYKE = ZoneInfo("Europe/Helsinki")
ARKIPAIVAT = ("Maanantai", "Tiistai", "Keskiviikko", "Torstai", "Perjantai")

# Pidempi "sulkuaika" on lähes varmasti väärin luettu teksti
MAKS_SULKU_PV = 120


# ---------- Päivämäärät ja viikot ----------

def tanaan(nyt: datetime) -> date:
    """Päivämäärä Suomessa (yöajot alkavat UTC-ajassa edellisen päivän puolella)."""
    return nyt.astimezone(AIKAVYOHYKE).date()


def maanantai(pv: date) -> date:
    return pv - timedelta(days=pv.weekday())


def kuluva_viikko(nyt: datetime) -> str:
    return maanantai(tanaan(nyt)).isoformat()


def seuraava_viikko(nyt: datetime) -> str:
    return (maanantai(tanaan(nyt)) + timedelta(days=7)).isoformat()


def lahin_pvm(paiva: int, kuukausi: int, viite: date) -> date | None:
    """
    "28.12." → se vuosi, jolla päivä osuu lähimmäs viitepäivää. Sivulle
    kirjoitettua vuotta ei käytetä: vuodenvaihteessa se on usein väärin.
    """
    ehdokkaat = []
    for vuosi in (viite.year - 1, viite.year, viite.year + 1):
        try:
            ehdokkaat.append(date(vuosi, kuukausi, paiva))
        except ValueError:
            continue
    return min(ehdokkaat, key=lambda d: abs((d - viite).days)) if ehdokkaat else None


def tulkitse_pvm(teksti: str, viite: date) -> date | None:
    """Ensimmäinen päivämäärä: "2026-12-21", "Maanantai 21.12.", "ke 9.12.2026"."""
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", teksti)
    if m:
        try:
            return date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            return None
    m = re.search(r"(?<![\d.])(\d{1,2})\s*\.\s*(\d{1,2})(?!\d)", teksti)
    return lahin_pvm(int(m[1]), int(m[2]), viite) if m else None


# "21.-23.12", "21. – 25.12.2026", "23.12.2026 – 3.1.2027", "24.12-6.1"
_JAKSO = (r"(?<![\d.])\d{1,2}\.\s*(?:\d{1,2}\.?\s*)?(?:\d{4}\s*)?[-–—]\s*"
          r"\d{1,2}\.\s*\d{1,2}(?!\d)\.?(?:\s*\d{4})?")
_PVM = r"(?<![\d.])\d{1,2}\.\s*\d{1,2}(?!\d)\.?(?:\s*\d{4})?"
_JAKSO_OSAT = re.compile(
    r"(\d{1,2})\.\s*(?:(\d{1,2})\.?\s*)?(?:\d{4}\s*)?[-–—]\s*(\d{1,2})\.\s*(\d{1,2})")


def tulkitse_jakso(teksti: str, viite: date) -> tuple[date, date] | None:
    """Tekstin ensimmäinen päivämääräväli, tai None."""
    for m in re.finditer(_JAKSO, teksti):
        osat = _JAKSO_OSAT.match(m.group(0))
        if not osat:
            continue
        pv1, kk1, pv2, kk2 = osat.groups()
        alku = lahin_pvm(int(pv1), int(kk1 or kk2), viite)
        if not alku:
            continue
        loppu = lahin_pvm(int(pv2), int(kk2), alku + timedelta(days=30))
        if loppu and 0 <= (loppu - alku).days <= MAKS_SULKU_PV:
            return alku, loppu
    return None


def viikko_otsikosta(teksti: str, viite: date) -> str | None:
    """
    Viikko listan otsikosta: ensisijaisesti päivämääräväli ("21.–25.12."),
    toissijaisesti viikkonumero ("Viikko 52"). Kaukana oleva viikko
    hylätään, koska se on todennäköisesti luettu väärin.
    """
    jakso = tulkitse_jakso(teksti, viite)
    if jakso:
        return maanantai(jakso[0]).isoformat()
    m = re.search(r"\b(?:viikkonumero|viikko|vko)\b\s*:?\s*(\d{1,2})\b", teksti, re.I)
    if not m:
        return None
    ehdokkaat = []
    for vuosi in (viite.year - 1, viite.year, viite.year + 1):
        try:
            ehdokkaat.append(date.fromisocalendar(vuosi, int(m[1]), 1))
        except ValueError:
            continue
    if not ehdokkaat:
        return None
    lahin = min(ehdokkaat, key=lambda d: abs((d - viite).days))
    return lahin.isoformat() if abs((lahin - viite).days) <= 60 else None


# ---------- Sulkuajat ----------

_SULKUSANA = (r"\b(?:suljettu(?:na)?|kiinni|\w*lom(?:alla|a|ailee\w*)|"
              r"ei\s+loun(?:asta|aita|asbuffe\w*))\b")
_AIKA = rf"(?:{_JAKSO}|{_PVM})"
_SULKU_ENNEN = re.compile(
    rf"{_SULKUSANA}[\s:,!]{{0,4}}(?:ajalla\s+)?({_AIKA}(?:\s*(?:ja|sekä|,|&)\s*{_AIKA})*)", re.I)
_SULKU_JALKEEN = re.compile(
    rf"({_AIKA})[\s:,]{{0,4}}(?:(?:välisen\s+ajan|ravintola(?:mme)?|on|olemme)\s+){{0,3}}{_SULKUSANA}",
    re.I)


def sulkuajat(teksti: str, viite: date) -> list[tuple[date, date]]:
    """
    Sivun tekstistä löytyvät sulkuajat, esim.
    "Suljettu 23.-27.12.2026 ja 1.1.-3.1.2027", "Olemme lomalla 21.12.-6.1.",
    "TO-LA 24.-26.12. Ei lounasbuffetia". Sulkusanan pitää olla aivan
    päivämäärän vieressä: "Supistetut aukioloajat 24.12-6.1" ei ole sulku.
    """
    palat: list[str] = []

    def talteen(m: re.Match) -> str:
        palat.extend(re.findall(_AIKA, m.group(1)))
        return " ¤ "   # estää saman kohdan tulkitsemisen toiseen kertaan

    teksti = _SULKU_ENNEN.sub(talteen, teksti)
    _SULKU_JALKEEN.sub(talteen, teksti)

    ajat: list[tuple[date, date]] = []
    for pala in palat:
        jakso = tulkitse_jakso(pala, viite)
        if not jakso:
            pv = tulkitse_pvm(pala, viite) if not re.search(r"[-–—]", pala) else None
            jakso = (pv, pv) if pv else None
        if jakso and jakso not in ajat:
            ajat.append(jakso)
    return ajat


def sulkupaivat(ajat: list[tuple[date, date]], viikko: str) -> list[dict]:
    """Viikon arkipäivät, jotka osuvat sulkuaikaan: [{paiva, ruoat: [], suljettu}]."""
    alku_ma = date.fromisoformat(viikko)
    tulos = []
    for i, nimi in enumerate(ARKIPAIVAT):
        pv = alku_ma + timedelta(days=i)
        osuma = next(((a, b) for a, b in ajat if a <= pv <= b), None)
        if osuma:
            a, b = osuma
            teksti = "Suljettu" if a == b else f"Suljettu {a.day}.{a.month}.–{b.day}.{b.month}."
            tulos.append({"paiva": nimi, "ruoat": [], "suljettu": teksti})
    return tulos


# ---------- Ilmoitusrivit ruokalistan seassa ----------

_JUHLA = (r"(?:joulua|joulun\s?aikaa|uutta\s?vuotta|pääsiäistä|vappua|juhannusta|"
          r"itsenäisyyspäivää)")
_ON_SULJETTU = re.compile(
    r"\b(?:suljettu(?:na)?|kiinni|closed|\w*lomalla|\w*lomailee)\b", re.I)
_EI_LOUNASTA = re.compile(
    r"\bei\s+loun(?:asta|aita|asbuffe\w*)\b"
    rf"|\b(?:hyvää|hauskaa|iloista|rauhallista|onnellista|ihanaa)\b.{{0,40}}\b{_JUHLA}\b"
    r"|\bmerry christmas\b|\bhappy (?:new year|holidays|easter)\b"
    r"|\bnähdään (?:jälleen|taas)\b|\bpalaamme\b|\bavoinna normaalisti\b", re.I)
_JUHLAPAIVA = re.compile(
    r"\W*(?:jouluaatto|(?:1\.\s*|2\.\s*)?joulupäivä|tapaninpäivä|uudenvuodenaatto|"
    r"uudenvuodenpäivä|uusivuosi|loppiainen|pitkäperjantai|(?:2\.\s*|toinen\s+)?pääsiäispäivä|"
    r"pääsiäismaanantai|vappu|vappuaatto|vapunpäivä|helatorstai|juhannusaatto|"
    r"juhannuspäivä|itsenäisyyspäivä|pyhäpäivä|arkipyhä)\W*", re.I)


def ilmoitus(rivi: str) -> str | None:
    """
    Onko rivi ilmoitus eikä ruoka? "SULJETTU!" → "Suljettu",
    "Hyvää joulua!" ja "Joulupäivä" → "Ei lounasta", ruoka → None.
    """
    if _ON_SULJETTU.search(rivi):
        return "Suljettu"
    if _EI_LOUNASTA.search(rivi) or _JUHLAPAIVA.fullmatch(rivi):
        return "Ei lounasta"
    return None
