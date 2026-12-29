# Capodarremail 2027

Menù illustrato per la cena del 31 dicembre 2026. Il sito include illustrazioni originali, animazioni, fuochi di mezzanotte e un PDF A4 stampabile.

## Anteprima locale

Dalla radice del progetto eseguire `python3 -m http.server 8000` e aprire http://localhost:8000.

## GitHub Pages

Creare una repository pubblica e caricare il progetto sul ramo `main`. In **Settings → Pages → Build and deployment**, selezionare **GitHub Actions**. Il workflow `Pubblica su GitHub Pages` pubblica il sito a ogni push su `main`. Se il primo workflow parte prima dell'attivazione di Pages, avviarlo nuovamente da **Actions**.

Per creare la repository `matvada/menu-capodanno-2026` con GitHub CLI, autenticarsi con `gh auth login`, poi eseguire `./tools/pubblica.sh` dalla radice. Lo script crea una repository pubblica, effettua il push e prova ad attivare Pages. Se il proprio account non dispone dei permessi necessari per attivare Pages tramite API, usare le impostazioni indicate sopra.

## Modifiche

I testi sono in `index.html`, lo stile in `stile.css` e le animazioni in `scena.js`. Le illustrazioni sono in `assets/`. I font locali e le relative licenze sono in `fonts/`.

Per rigenerare il PDF aggiornare anche i testi in `tools/genera_pdf.py`, installare Pillow e ReportLab e avviare `python3 tools/genera_pdf.py`.

## Copertina interattiva

Il cielo, i fuochi, i nastri e l’orologio sono livelli separati in `assets/`.
Le lancette sono SVG animati. Il puntatore e lo scorrimento controllano la
parallasse. Toccando il cielo si accendono i fuochi e selezionando l’orologio
si apre la festa di mezzanotte. Le animazioni rispettano le preferenze di
movimento ridotto del dispositivo.
