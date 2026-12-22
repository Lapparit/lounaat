# Hervannan lounaat 🍽️

Automaattisesti päivittyvä HTML-sivu joka näyttää Hervannan ravintoloiden lounaslistat yhdellä sivulla.

## Mitä tämä sisältää

- `scrape.py` — Python-scripti joka käy hakemassa lounaslistat
- `laatu.py` — Tarkistaa haetun datan ja päättää julkaistaanko se
- `viikot.py` — Päättelee mille viikolle lista kuuluu ja milloin ravintola on suljettu
- `tarkista_data.py` — Varmistaa että `lounaat.json` on rakenteeltaan ehjä
- `test_scrape.py` — Testit, jotka ajetaan jokaisesta muutoksesta
- `lounaat.json` — Tallennettu data (luodaan ensimmäisen ajon jälkeen)
- `index.html` — Sivu joka näyttää lounaat selaimessa
- `app.js` — Sivun toiminnallisuus (erillään, jotta tietoturvasääntö toimii)
- `.github/workflows/paivita.yml` — Hakee uudet listat joka yö
- `.github/workflows/julkaise.yml` — Julkaisee sivun GitHub Pagesissa
- `.github/workflows/testit.yml` — Ajaa testit jokaisesta muutoksesta

## Vaiheittainen pystytys (sinulle joka et osaa koodata)

### 1. Luo GitHub-tili (jos ei ole)

Mene osoitteeseen https://github.com → "Sign up". Ilmainen.

### 2. Luo uusi repositorio

1. Klikkaa oikeasta yläkulmasta `+` → `New repository`
2. Nimi: esim. `lounaat-tampere` (tai mikä tahansa)
3. Valitse **Public** (jotta GitHub Pages toimii ilmaiseksi)
4. Älä valitse "Add README" — meillä on jo
5. Klikkaa `Create repository`

### 3. Lataa tiedostot reposta

Helpoin tapa: **GitHub Web-käyttöliittymä**.

1. Sinulla on nyt tyhjä repo. Klikkaa "uploading an existing file" -linkkiä.
2. Vedä tähän kaikki tiedostot ja kansiot tästä projektista:
   - `scrape.py`
   - `index.html`
   - `requirements.txt`
   - `.gitignore`
   - `README.md`
   - `.github` -kansio (sisältää workflows-alikansion)
3. Kirjoita commit-viesti, esim. "Ensimmäinen versio"
4. Klikkaa `Commit changes`

**Huom:** jos `.github`-kansio ei tule mukaan vetämällä, sinun täytyy tehdä se manuaalisesti:
- Klikkaa `Add file` → `Create new file`
- Kirjoita nimeksi: `.github/workflows/paivita.yml`
- Liitä sisältö
- Toista tiedostolle `.github/workflows/julkaise.yml`

### 4. Aktivoi GitHub Actions ja Pages

**GitHub Actions** (jotta scriptit ajetaan automaattisesti):

1. Mene reposi `Actions`-välilehdelle
2. Jos näkyy "Workflows aren't being run on this forked repository" -viesti, klikkaa että haluat ajaa ne. Yleensä uusilla repoilla tämä ei tule esiin.

**GitHub Pages** (jotta sivu julkaistaan nettiin):

1. Mene reposi `Settings`-välilehdelle
2. Vasemmasta sivupalkista valitse `Pages`
3. Kohdassa "Build and deployment", "Source": valitse `GitHub Actions`
4. Tallenna

### 5. Aja scraper ensimmäisen kerran

Scraperi tarvitsee ajaa ensimmäisen kerran että `lounaat.json` syntyy.

1. Mene `Actions`-välilehdelle
2. Klikkaa vasemmalta `Päivitä lounaat`
3. Oikealla on nappi `Run workflow` → klikkaa sitä → klikkaa vihreää `Run workflow` -nappia
4. Odota 1-2 minuuttia. Sivu päivittyy ja näet työn etenemisen.
5. Kun työ on valmis (vihreä ✓), `lounaat.json` on tallennettu repoon.

### 6. Avaa sivusi

Sivun osoite on muotoa:

```
https://KAYTTAJANIMESI.github.io/REPOSI-NIMI/
```

Esim. jos käyttäjänimesi on `matti` ja repo on `lounaat-tampere`:
`https://matti.github.io/lounaat-tampere/`

Voit löytää tarkan osoitteen `Settings → Pages` -sivulta.

Voi mennä 5-10 minuuttia ennen kuin sivu on saatavilla ensimmäisen kerran.

## Mitä jatkossa?

- **Joka yö ja arkiaamu** GitHub Actions ajaa scriptin automaattisesti ja päivittää lounaat
- Sivu päivittyy itsestään
- **Et joudu tekemään mitään** ellei jonkin ravintolan sivu muutu — ja silloinkin
  saat siitä automaattisen ilmoituksen (katso "Automaattinen laadunvalvonta")

## Automaattinen laadunvalvonta

Ravintoloiden sivut muuttuvat aika ajoin, ja silloin jokin scraperi lakkaa
toimimasta. Tämä hoituu ilman että sinun tarvitsee seurata mitään:

1. **Väärän viikon ruokia ei näytetä.** Jokaisella listalla on tieto siitä,
   mille viikolle se kuuluu. Jos ravintola ei ole vielä julkaissut tämän viikon
   listaa, kortissa lukee niin. Jos ravintola julkaisee ensi viikon listan
   etukäteen, se tulee näkyviin vasta viikon vaihtuessa.
2. **Sulkuajat tunnistetaan.** "Suljettu 23.12.–6.1." ja "Hyvää joulua!" näkyvät
   ilmoituksina, eivät ruokina. Lyhyt pyhäviikon lista ei ole virhe.
3. **Sivusto ei mene tyhjäksi.** Jos ravintolan lista näyttää rikkinäiseltä
   (tyhjä, sama teksti joka päivälle, hintoja tai yhteystietoja ruokien
   seassa, poikkeuksellisen pitkiä rivejä), edellisen onnistuneen haun lista
   jää näkyviin saman viikon loppuun. Kortissa lukee silloin "Ei päivittynyt" ja päivämäärä.
4. **Saat ilmoituksen.** Jos sama ravintola on rikki yli 60 tuntia, GitHub
   avaa automaattisesti issuen "Scraper rikki: <ravintola>". Sähköposti tulee
   GitHubin omista ilmoituksista. Yksi issue per ravintola — samasta viasta ei
   tule uutta viestiä joka aamu. Kun lista toimii taas, issue sulkeutuu itse.
5. **Rikkinäinen muutos ei pääse sivustolle.** Jokaisesta pull requestista ja
   main-haaran pushista ajetaan testit ja `lounaat.json`:n rakennetarkistus.

Viikonloppu ei laukaise hälytystä: osa lähteistä julkaisee uuden viikon listan
vasta maanantaina, ja 60 tunnin raja on tätä väljempi.

### Kun issue ilmestyy

Avaa Claude Code ja sano esimerkiksi *"korjaa Kontukeittiön scraper, katso
issue #12"*. Issuessa on ravintolan nimi, lähdeosoite ja mitä tarkistus havaitsi.
Korjauksen jälkeen issue sulkeutuu automaattisesti seuraavassa yöajossa.

## Tietoturva pähkinänkuoressa

Tämä sivusto on **staattinen**: se on pelkkiä tiedostoja GitHubin palvelimella.
Ei tietokantaa, ei käyttäjätilejä, ei salasanoja, ei lomakkeita. Siksi suurin
osa verkkosivujen tavallisista riskeistä ei koske tätä lainkaan.

Yksi todellinen riski silti on. Sivu näyttää tekstiä, joka on haettu
ravintoloiden omilta sivuilta. Jos jonkun ravintolan sivu joutuisi vääriin
käsiin, sinne voisi ilmestyä lounaslistan sekaan koodia. Ilman suojausta
selain voisi ajaa sen sinun sivullasi. Tätä kutsutaan nimellä **XSS**
(cross-site scripting). Näin se on estetty:

| Suojaus | Mitä se tekee |
|---|---|
| Tekstin muuntaminen (`escapoi`) | Ravintoloilta tuleva sisältö näytetään aina tekstinä, ei koodina. `<script>` näkyy ruudulla kirjaimina eikä tee mitään. |
| Tietoturvasääntö (CSP) | Selain saa ladata vain tämän sivuston omia tiedostoja. Vaikka koodia jotenkin päätyisi sivulle, selain kieltäytyy ajamasta sitä eikä sivu voi lähettää tietoa muualle. |
| Osoitteiden tarkistus | Linkkeihin kelpaa vain tavallinen `http`- tai `https`-osoite. Esimerkiksi `javascript:`-alkuinen osoite jätetään kokonaan pois. |
| `rel="noopener noreferrer"` | Ravintolan sivu ei uudessa välilehdessä pääse käsiksi tähän sivuun eikä saa tietoa siitä, mistä kävijä tuli. |

Myös listojen hakeminen on suojattu:

- **Latauskoko rajattu 10 megatavuun.** Rikkinäinen tai vihamielinen palvelin ei
  voi jumittaa ajoa syöttämällä loputtomasti dataa.
- **Seuratut osoitteet rajattu.** Kun scraperi seuraa ravintolan sivulta
  löytynyttä PDF:ää tai kuvaa, osoitteen on oltava saman ravintolan sivustolla.
- **Kuvapommin esto.** Pieni kuvatiedosto ei voi purkautua jättikokoiseksi ja
  syödä muistia.
- **Issue-tekstin siivous.** Automaattiseen vikailmoitukseen päätyvä pätkä
  ravintolan sivua siivotaan ensin, jotta se ei voi esiintyä linkkinä tai ohjeena.
- **Riippuvuudet kiinnitetty versioon.** Jos jonkin käytetyn kirjaston uusi
  julkaisu joutuisi vääriin käsiin, se ei päädy ajoon itsestään. Dependabot
  ehdottaa päivitykset pull requestina ja testit ajetaan ennen yhdistämistä.

### Mitä sinun on hyvä tietää

- **Älä koskaan laita salasanoja tai avaimia tähän repoon.** Repo on julkinen,
  joten kaikki sen tiedostot näkyvät kaikille. Scrape.py:ssä oleva
  Lounastaja-avain ei ole salaisuus: se on ravintolan omalla sivulla julkisesti
  esillä, jotta selain voi hakea listan.
- **GitHub-tunnuksesi on tämän sivuston avain.** Ota siihen käyttöön
  kaksivaiheinen tunnistautuminen, jos et ole vielä tehnyt sitä. Jos joku pääsee
  tunnuksellesi, hän voi muuttaa sivuston sisältöä.
- **Kävijöistä ei kerätä mitään.** Sivu ei käytä seurantaa eikä evästeitä.
  Suosikit tallentuvat vain sinun oman selaimesi muistiin, eivät palvelimelle.
- **Mahdollinen lisäaskel:** GitHub Actions -paketit voi kiinnittää tarkkaan
  versiotunnisteeseen (SHA) pelkän `v4`-merkinnän sijaan. Se suojaa siltä, että
  paketin uusi versio muuttuisi haitalliseksi. Dependabot osaa päivittää myös
  näitä.

## Jos jokin ei toimi

Tämä on melko todennäköistä — jokainen ravintolasivu on erilainen ja niiden rakenne voi muuttua. Yleisscraperi (`scrape_yleinen`) on epäluotettava ja saattaa tuottaa hassuja tuloksia.

**Jos joku ravintola näyttää tyhjältä tai sekavalta:**

1. Avaa scrape.py
2. Etsi kyseisen ravintolan rivi (`RAVINTOLAT`-listassa)
3. Voit pyytää AI-apua kirjoittamaan paremman scrapen vain sille ravintolalle. Anna AI:lle:
   - Linkki ravintolan sivulle
   - Nykyinen scrape.py
   - Pyydä että se kirjoittaa uuden funktion ja päivittää `RAVINTOLAT`-listan

**Jos scriptin ajo epäonnistuu:**

- Mene `Actions`-välilehdelle ja katso virheilmoitus
- Yleisin syy: jonkin ravintolan sivu on alhaalla tai sen rakenne on muuttunut

## Tämän hetkinen tila ravintoloittain

Tila tarkistettu 22.12.2026 vertaamalla dataa ravintoloiden omiin sivuihin:

| Ravintola | Tila | Lähde |
|-----------|------|-------|
| Aito kotilounas Sääksjärvi | ✅ Toimii (HTML-lista, PDF varalla) | Oma sivu |
| Caffitella | ✅ Toimii | Oma sivu |
| Farmi (Antell) | ✅ Toimii | Antell |
| Fastelle | ✅ Toimii | Linkosuo |
| Hermia 5 | ✅ Toimii | Sodexo JSON |
| Hermia 6 | ✅ Toimii | Sodexo JSON |
| Munkkimiehet | ✅ Toimii (OCR kuvasta) | Oma sivu |
| Ravintola Osku | ✅ Toimii | Oma sivu |
| Ruskon Helmi | ✅ Toimii | Oma sivu |
| Hertta | ✅ Toimii | Linkosuo |
| Kontukeittiö | ✅ Toimii (oman sivun Lounastaja-widgetin rajapinta, lounaat.info varalla) | Oma sivu |
| Orvokki | ✅ Toimii | Linkosuo |
| Reaktori | ✅ Toimii (sivun upotettu JSON) | Compass Group |
| Sisu | ✅ Toimii arkisin (viikonloppuna lounaat.info ei vielä näytä uutta viikkoa) | Lounaat.info |
| Speakeasy | ✅ Toimii | Oma sivu |
| Heval | 🔗 Vain linkki | — |
| Malabadi | 🔗 Vain linkki | — |
| Malakai | 🔗 Vain linkki | — |

⚠️ = scrapaus saattaa tuottaa hassuja tuloksia, korjattava sen mukaan miltä lopputulos näyttää
