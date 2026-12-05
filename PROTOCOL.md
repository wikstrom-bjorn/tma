# TMA – Teach Me Anything

Wide context, deeper learning.

Ett protokoll för att lära sig *vad som helst* från en källa (ämne, bok, video, podd)
utan att fastna i frontlinjen eller drunkna i grunder.

## Grundprinciper

1. **Frontlinjen först.** Börja med varför ämnet finns, vad som är levande och omtvistat,
   och vad man kan göra med det. Grunderna blir motiverade av frontlinjen, inte tvärtom.
2. **En fråga i taget.** Aldrig en läsvägg. Varje steg är en liten yta med ett tydligt mål.
3. **Nedstigning på begäran.** Varje begrepp i frontlinjen är en *lucka* som kan öppnas
   till en grundnivå – bara när användaren behöver den.
4. **Retrieval före förklaring.** En checkpoint kräver att användaren själv formulerar –
   igenkänning räknas inte som förståelse.
5. **Källtrohet.** Påståenden om en källa ska gå att spåra till den. Osäkerhet märks.
   Referenser hittas aldrig på.
6. **Adaptivt djup.** Ett rätt svar går uppåt (fler nyanser, fler konflikter), ett fel går
   nedåt (grund, analogi, exempel). Användarens svar styr, inte en fast sekvens.
7. **Små lärdomar.** En nivå per lektion, ca 5–10 minuter i text, ljud eller bild.
8. **Visuals bär struktur.** Ett diagram visar en relation, inte dekoration.
9. **Allt sparas.** Lärarkarta, svar och öppnade luckor sparas så arbetet kan återupptas.

## Lärarkartan (format)

```markdown
# <Ämne>

## 0. Källa och avgränsning
- Källa: <fil/URL/ämne>
- Vad detta är: <en rad>
- Vad det inte är: <en rad>

## 1. Frontlinje (wide context)
- Varför finns detta? <problem som det svarar på>
- Vad är levande? <frågor som inte är avgjorda>
- Vad kan man göra med det? <användning>
- Tre ankare: <begrepp> – <begrepp> – <begrepp>

## 2. Begrepp (deeper learning, per ankare)
### <begrepp 1>
- Kort förklaring:
- Analogi:
- Checkpoint: <fråga som kräver egen formulering>
- Grund som kan öppnas: <vad som behövs om svaret blir fel>

## 3. Grunder (på begäran)
<fylls bara om en checkpoint misslyckas>

## 4. Dialogunderlag (för en AI-persona)
- Frågor att ställa, i ökande svårighet:
- Vanliga missförstånd:
- Vad som är svårt att förstå och varför:

## 5. Nästa steg
- Att läsa / lyssna på:
- Att göra:
```

## Regler för innehållet

- Inga påhittade referenser, siffror eller citat. Osäkert markeras som osäkert.
- Om källan är en bok/video/podd: skilj på *vad källan säger* och *allmän kunskap*
  (`KÄLLA` / `UTANFÖR KÄLLA`).
- En checkpoint ska gå att bedöma: antingen innehåller svaret de centrala orden,
  eller så avgör användaren själv om det var rätt.
- En lucka öppnas bara när användaren ber om det eller missar sin checkpoint.

## Leverabler

| Fil | Innehåll |
|---|---|
| `larkarta.md` | frontlinje, ankare, checkpoints, dialogunderlag |
| `roster/*.wav` | inläsning per nivå (lokal TTS, valfritt) |
| `visuals/*.png` | ett pixelkort per nivå (valfritt) |
| `svar.jsonl` | användarens checkpoint-svar, för återupptagning och anpassning |

## Varför frontlinjen först (motivering)

Målet är inte att täcka grunder, utan att bygga nyfikenhet med en **konkret insikt om vad slutet är**: vad man kan göra, se eller förstå när man är klar.

- **ADHD:** drivs av intresse, nyhet, utmaning och brådska – inte av "det är nyttigt". En abstrakt grund utan mål tappar engagemanget; frontlinjen med ett tydligt slutmål håller det vid liv.
- **AuDHD:** dragningen mot nyhet (ADHD) lever samtidigt med behovet av förutsägbarhet och kontroll (autism). Därför: **samma struktur varje gång, nytt innehåll varje gång** – igenkännbar form, nytt material.
- **Arbetsminne:** en nivå i taget, korta loopar och omedelbar återkoppling. Ingen lång kedja innan en checkpoint.
- **Nedstigningen ska sluta i en vinst** – en lucka som öppnats är en avslutad liten cykel, inte början på en lång kurs.

Invariant: *entry = hög nivå med konkret slutmål; varje steg = kort och avslutat.*

Detta ersätter inte frågan om förkunskap – men för den här användaren är motivation och arbetsminne den avgörande begränsningen, inte kompetensnivå.
