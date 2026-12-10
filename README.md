# Knjižni kotiček

**Predmet:** Razvoj programske opreme  
**Status projekta:** V razvoju

## Opis projekta
# Knjižni kotiček

**Predmet:** Razvoj programske opreme  
**Status projekta:** V razvoju

## Opis projekta

Cilj projekta je razvoj funkcionalne spletne trgovine za prodajo knjig, ki uporabnikom omogoča pregledovanje knjig, iskanje, filtriranje, upravljanje nakupovalne košarice in oddajo naročil.

Aplikacija bo vključevala tudi administrativni del za upravljanje knjig, kategorij, zaloge, uporabnikov in naročil. Poudarek bo na preglednosti, varnosti in enostavni uporabi na različnih napravah.

## Uporabljene tehnologije

| Tehnologija | Namen uporabe |
| --- | --- |
| [PostgreSQL](https://www.postgresql.org/) | Odprtokodna relacijska podatkovna baza za shranjevanje knjig, uporabnikov in naročil. |
| [Python](https://www.python.org/) | Programski jezik za razvoj zalednega dela aplikacije. |
| [Flask](https://flask.palletsprojects.com/) | Lahko spletno ogrodje za implementacijo REST API-ja in poslovne logike. |
| [Vue.js](https://vuejs.org/) | Ogrodje za razvoj interaktivnega uporabniškega vmesnika. |
| [GitHub](https://github.com/) | Gostovanje izvorne kode, upravljanje različic z Gitom in sodelovanje razvijalcev. |
| [Jira](https://www.atlassian.com/software/jira) | Načrtovanje sprintov, razdeljevanje nalog in spremljanje napredka. |
| [NGINX](https://nginx.org/) | Povratni posredniški strežnik in porazdeljevanje obremenitve (load balancing). |
| [cloudflared](https://github.com/cloudflare/cloudflared) | Usmerjanje spletnega prometa do aplikacije prek Cloudflare Tunnel. |
Cilj projekta je razvoj funkcionalne spletne trgovine za prodajo knjig, ki uporabnikom omogoča pregledovanje knjig, iskanje, filtriranje, upravljanje nakupovalne košarice in oddajo naročil.

Aplikacija bo vključevala tudi administrativni del za upravljanje knjig, kategorij, zaloge, uporabnikov in naročil. Poudarek bo na preglednosti, varnosti in enostavni uporabi na različnih napravah.

## Uporabljene tehnologije

| Tehnologija | Namen uporabe |
| --- | --- |
| [PostgreSQL](https://www.postgresql.org/) | Odprtokodna relacijska podatkovna baza za shranjevanje knjig, uporabnikov in naročil. |
| [Python](https://www.python.org/) | Programski jezik za razvoj zalednega dela aplikacije. |
| [Flask](https://flask.palletsprojects.com/) | Lahko spletno ogrodje za implementacijo REST API-ja in poslovne logike. |
| [Vue.js](https://vuejs.org/) | Ogrodje za razvoj interaktivnega uporabniškega vmesnika. |
| [GitHub](https://github.com/) | Gostovanje izvorne kode, upravljanje različic z Gitom in sodelovanje razvijalcev. |
| [Jira](https://www.atlassian.com/software/jira) | Načrtovanje sprintov, razdeljevanje nalog in spremljanje napredka. |
| [NGINX](https://nginx.org/) | Povratni posredniški strežnik in porazdeljevanje obremenitve (load balancing). |
| [cloudflared](https://github.com/cloudflare/cloudflared) | Usmerjanje spletnega prometa do aplikacije prek Cloudflare Tunnel. |

## Načrtovane funkcionalnosti

### 1. Knjige in kategorije

- Prikaz vseh knjig.
- Prikaz podrobnosti knjige (naslov, avtor, opis, cena, naslovnica in zaloga).
- Razvrščanje knjig po kategorijah oziroma žanrih.
- Iskanje knjig po naslovu in avtorju.
- Filtriranje knjig po kategoriji in ceni.
- Razvrščanje knjig po ceni in naslovu.
### 1. Knjige in kategorije

- Prikaz vseh knjig.
- Prikaz podrobnosti knjige (naslov, avtor, opis, cena, naslovnica in zaloga).
- Razvrščanje knjig po kategorijah oziroma žanrih.
- Iskanje knjig po naslovu in avtorju.
- Filtriranje knjig po kategoriji in ceni.
- Razvrščanje knjig po ceni in naslovu.

### 2. Registracija in prijava

### 2. Registracija in prijava

- Registracija novih uporabnikov.
- Prijava z e-poštnim naslovom in geslom ter odjava.
- Varno shranjevanje gesel z zgoščevanjem.
- Prijava z e-poštnim naslovom in geslom ter odjava.
- Varno shranjevanje gesel z zgoščevanjem.
- Preverjanje pravilnosti prijavnih podatkov.
- Upravljanje uporabniških sej.
- Zaščita strani, ki zahtevajo prijavo.
- Razlikovanje med običajnimi uporabniki in administratorji.

### 3. Uporabniški profil


- Pregled uporabniškega profila.
- Urejanje osebnih podatkov.
- Spreminjanje gesla.
- Pregled zgodovine naročil.

### 4. Nakupovalna košarica

- Dodajanje in odstranjevanje knjig iz košarice.
- Spreminjanje količine knjig.

- Dodajanje in odstranjevanje knjig iz košarice.
- Spreminjanje količine knjig.
- Prikaz skupne vrednosti košarice.
- Praznjenje nakupovalne košarice.

### 5. Naročila


- Oddaja naročila.
- Vnos podatkov za dostavo.
- Izbira načina plačila.
- Pregled in potrditev naročila.
- Pregled zgodovine naročil.
- Spremljanje statusa naročila.

### 6. Administracija

- Dodajanje, urejanje in brisanje knjig.
- Upravljanje kategorij knjig in zaloge.

- Dodajanje, urejanje in brisanje knjig.
- Upravljanje kategorij knjig in zaloge.
- Pregled in upravljanje naročil.
- Spreminjanje statusa naročil.
- Pregled in upravljanje uporabnikov.

### 7. Uporabniški vmesnik


- Odziven prikaz na računalnikih, tablicah in mobilnih napravah.
- Pregledna navigacija po spletni knjigarni.
- Pregledna navigacija po spletni knjigarni.
- Obrazci za registracijo in prijavo.
- Preverjanje pravilnosti vnesenih podatkov.
- Prikaz obvestil in sporočil o napakah.

## Arhitektura aplikacije

Uporabniški vmesnik bo razvit v Vue.js in bo prek REST API-ja komuniciral z zalednim delom, razvitim v Pythonu z ogrodjem Flask. Zaledni del bo dostopal do podatkovne baze PostgreSQL. Za posredovanje zahtev in porazdeljevanje obremenitve bo uporabljen NGINX, za zunanji dostop pa cloudflared.

## Namestitev in zagon

### Predvidene zahteve

- Python in pip
- Node.js in npm
- PostgreSQL
- Git
- NGINX in cloudflared za namestitev na strežniku

Podrobna navodila za namestitev odvisnosti, konfiguracijo podatkovne baze, nastavitev okoljskih spremenljivk in zagon aplikacije bodo dodana med nadaljnjim razvojem projekta.

## Uporaba aplikacije

Predviden postopek nakupa:

1. Uporabnik odpre spletno knjigarno.
2. Poišče knjigo ali izbere kategorijo.
3. Pregleda podrobnosti knjige in jo doda v košarico.
4. Pregleda košarico in po potrebi spremeni količine.
5. Se registrira oziroma prijavi, če še ni prijavljen.
6. Vnese podatke za dostavo in izbere način plačila.
7. Pregleda in potrdi naročilo.
8. V uporabniškem profilu spremlja status naročila.

Administrator bo prek zaščitenega administrativnega vmesnika upravljal knjige, zalogo, kategorije, uporabnike in naročila.

## Zaslonski posnetki

Zaslonski posnetki uporabniškega vmesnika bodo dodani, ko bodo ustrezne funkcionalnosti razvite.

## Razvojni načrt (Roadmap)

Projekt je načrtovan v devetih enotedenskih sprintih. Predlagana razdelitev dela je naslednja:

| Sprint | Načrtovane naloge |
| --- | --- |
| 1 | Načrtovanje projekta, priprava razvojnega okolja, GitHub in Jira. |
| 2 | Načrtovanje podatkovne baze in vzpostavitev zalednega dela. |
| 3 | Prikaz knjig, kategorij in podrobnosti knjig. |
| 4 | Iskanje, filtriranje in razvrščanje knjig. |
| 5 | Registracija, prijava in uporabniški profil. |
| 6 | Nakupovalna košarica. |
| 7 | Oddaja naročil in pregled zgodovine naročil. |
| 8 | Administrativni vmesnik in upravljanje zaloge. |
| 9 | Testiranje, odpravljanje napak, namestitev in končna predstavitev. |

Razvojni načrt bomo prilagajali glede na dejanski napredek in povratne informacije profesorja.

## Testiranje

Načrtujemo testiranje delovanja REST API-ja, povezave s podatkovno bazo, registracije in prijave, uporabniških pravic, košarice, naročil in odzivnosti uporabniškega vmesnika. Navodila za izvajanje testov bodo dodana med razvojem.

## Prispevanje k projektu

Predvideni način sodelovanja članov razvojne ekipe:

1. Izbira oziroma prevzem naloge v Jiri.
2. Ustvarjanje ločene razvojne veje v Gitu.
3. Implementacija in testiranje funkcionalnosti.
4. Oddaja sprememb na GitHub.
5. Ustvarjanje zahtevka za združitev (Pull Request).
6. Pregled kode in združitev potrjenih sprememb.
7. Posodobitev statusa naloge v Jiri.

## Podpora

Za prijavo napak in predloge izboljšav je predvidena uporaba Jire.

## Avtorji in zahvala

Projekt razvija skupina študentov v okviru predmeta Razvoj programske opreme.

- Tinkara Grum
- Kevin Poredoš
- Klaudija Jakše

Zahvaljujemo se profesorju za usmerjanje in povratne informacije med razvojem projekta.
