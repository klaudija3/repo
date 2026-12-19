# Knjižni kotiček – frontend

Spletni vmesnik knjigarne uporablja Vue 3 in Vite.

## Namestitev in zagon

Potrebuješ Node.js 22.18 ali novejšo različico iz veje 22.x oziroma Node.js 24.12 ali novejši ter npm.

Iz korenske mape repozitorija zaženi:

```sh
cd frontend
npm install
npm run dev
```

Odpri naslov, ki ga izpiše Vite. Privzeto je to http://localhost:5173.

## Povezava z zaledjem

Za prikaz knjig zaženi Flask API v ločenem terminalu in uvozi začetne podatke. Postopek je opisan v [navodilih za zaledje](../backend/README.md#quick-start-linuxdebian) in [navodilih za podatkovno bazo](../database/README.md#quick-start).

Med razvojem Vite posreduje zahteve na `/api` in `/auth` do `http://127.0.0.1:3000`. Če uporabljaš drug API, ustvari datoteko `frontend/.env.local` in nastavi njegov polni osnovni URL, vključno s predpono `/api`. Prijava uporablja `/auth` na istem zaledju.

```dotenv
VITE_API_URL=http://localhost:3001/api
```

Po spremembi nastavitve ponovno zaženi Vite. Dosegljivost privzetega API-ja lahko preveriš na http://127.0.0.1:3000/health.

## Gradnja, testi in lint

Naslednje ukaze zaženi iz mape `frontend`.

| Ukaz | Namen |
| --- | --- |
| `npm run build` | Ustvari produkcijsko gradnjo v mapi `dist`. |
| `npm run preview` | Lokalno prikaže že zgrajeno različico. |
| `npm run test` | Enkrat zažene zbirko testov Vitest. |
| `npm run test:watch` | Ob spremembah samodejno ponovno zažene teste. |
| `npm run lint` | Zažene Oxlint in ESLint ter samodejno popravi podprte kršitve. |

Datoteke `*.test.js` dodaj poleg kode, ki jo testirajo. Testne funkcije uvozi iz `vitest`. Za teste shrambe Pinia v `beforeEach` ustvari svežo instanco. Komponente izriši z `mount` iz `@vue/test-utils` in dodaj potrebne vtičnike. Vitest za preverjanje DOM-a uporablja jsdom.
