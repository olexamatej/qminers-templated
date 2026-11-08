# Co si přenášíme do dalšího kola

Všechna čísla níže jsou z Round 1 (archivovaná páska `362e8208…`). Pro Round 2 šlo o hypotézy; čísla z Round 2 reportů jsou na archivované pásce `88ff641e…`. Pro aktuální Round 3 jsou obojí hypotézy: baseline a aktivní modely je nutné znovu změřit na [Round 3 train](ROUND3_SPLITS.cs.md).

**Po Round 2:** poučení z vítěze (Delfini) a pravidla pro všechny nové strategie jsou v [FUTURE_STRATEGIES.md](FUTURE_STRATEGIES.md) (skryté inserty jako signál skoku, žádné stale kotace přes skok, plochá penalta).

Pracovní základ je HB5. Uživatel potvrdil jeho submission a přibližně 701 374 PnL na private proti 696 155 lokálně. Zisk na lot je téměř stejný. To podporuje přenos v tomto běhu; není to měření HB6 ani důkaz pro libovolný nový trh.

## Mechanismy, které se vyplatilo zachovat

- Základní maker, udržení fronty a využití penalty-free pásma. [queue-mm](r1-20261107-130600z-queue-mm/README.md) zlepšil původní C001.
- Krátká lineární predikce z počtu objednávek a toku posouvá fair value. [HB1](r1-20261107-135000z-hybrid-mm/README.md) zlepšil validation proti queue-mm o 26 %. Úplné stažení ohrožené kotace často prohrálo proti jejímu posunu o tick zpět.
- Spread-1 take-replace. [G](r1-20261107-151500z-take-replace/README.md) spojil silný forecast, uvolnění kapacity a IOC. Samotné obecné takes dříve nepomohly; záleží na konkrétní execution integraci.
- Brány a online kalibrace takes ve V, potom ENTRY v [HB5](r1-20261107-164500z-hb5-promotion/README.md). Oddělovat G → V → HB5. Kalibrace HB5 zvyšuje práh pro takes, ale netlumí forecast v pasivním kotování.
- [G-calm](r1-20261107-164500z-take-replace-pareto/README.md) je riziková alternativa: méně takes a menší citlivost na nadhodnocenou predikci za cenu části nominálního zisku. Není vyšší-PnL nástupce HB5.

## Co už stejným způsobem neopakovat

- Přímá optimalizace mnoha policy koeficientů na PnL. Stopa F zkusila 176 variant, zisky na tuning oknech se na pozdější okno a starou pásku nepřenesly.
- Bezpodmínečné inventory skew, hlubší vrstvy blokující kapacitu, výrazné škrcení objemu a kotování nad bezpečné pásmo. Dosavadní implementace ztrácely nebo generovaly velké pokuty.
- Stejné jednoduché QI/OFI/flow withdrawal filtry. Jejich selhání neznamená, že tyto informace nepomáhají uvnitř forecastu.
- Větší model pouze kvůli lepšímu R². Vyšší přesnost často nevytvořila vyšší obchodní PnL. Měřit forecast a jeho využití odděleně.
- Oracle replay konkrétní pásky. Patří k označeným hindsight diagnostikám, ne mezi přenositelné strategie.

## Otevřené možnosti

HB6 skill gate, kauzální výběr forecast expertů R a blendy U/Z zaslouží samostatné ablace proti HB5. Některé mají lepší starou pásku, ale jejich výběr už tato data použil. HB6 nemá doložený private výsledek a Z nemělo dokončený finální handoff. Neoznačovat je automaticky jako lepší modely.

## Nová společná reference

[25 dokončených replayů](r1-20261107-175800z-walk-forward-baselines/RESULTS.cs.md) novým train-only defaultem dává HB5 262916, V 258573, G 255385, HB1 218188 a queue-mm 179678. HB5 poráží V i G ve všech pěti oknech. Tato čísla nahrazují míchání historických skóre pro budoucí porovnání; nejsou PnL celé pásky ani nově nezávislý holdout.

## Co se změnilo v evaluaci

Pro nové experimenty použít [výchozí walk-forward](WALK_FORWARD.cs.md). Máme také dokončenou [HB5 CV studii](r1-20261107-165500z-hb5-cross-validation/COMPARISON.md): všech 15 oken ziskových, expanding měl vyšší průměr než rolling. Její rozsah zahrnoval i dřívější validation, takže její headline se nesrovnává s novým train-only defaultem.

Souvislý full replay, resetované bloky a předpovědi fitované na budoucích foldech odpovídají na různé otázky. Původní výsledky zůstávají dohledatelné; společný nový baseline bridge nahrazuje jejich míchání v jednom žebříčku. PnL/s pomáhá se srovnáním délek, ale neopraví různé trhy ani rozdílné časové pokrytí.

Staré modely jsou fyzicky přesunuté do [archivu Round 1](../strategies/archive/round1/README.md), bez změny kódu. Ve `strategies/` zůstávají pouze aktivní modely a template.

Aktivní modely a jejich přesné zdroje určuje [active.json](../strategies/active.json). Všechny původní reporty, zdroje a runner records zůstávají v rozbalovacím historickém katalogu. [Podrobný audit](../archive/round2/research/round2_preparation_20261107/README.cs.md) obsahuje historii a omezení evidence.
