# Kolik lze na R2 získat s dokonalou znalostí budoucnosti

**Na první hodině R2 jsme našli oracle, který ve skutečném simulátoru vydělal 903 223,07 po pokutách. To je dosažitelná dolní mez maxima, nikoliv prokázané maximum.**

Autor měření: Dominik Huml / `gpt-6.1-sol` / medium. Registrace před měřením: `c9093485`, experiment `r2-20261107-204500z-oracle-capacity`. Použité workflow: projektový market-experiment a feature-verification. Zkoumáme necausální hindsight kapacitu, nikoliv novou obchodovatelnou predikci.

## Srovnání na přesně stejné pásce

| Metoda | Native simulator PnL | Pokuta | Obchodované loty | Koncová inventory |
| --- | ---: | ---: | ---: | ---: |
| Současný HB5, pevné historické váhy, bez budoucích informací | 55 423,52 | 659,48 | 749 414 | +100 |
| Oracle IOC s pevným výhledem 1 s | 263 904,00 | 0 | 109 498 | 0 |
| Oracle maker + taker, plánování celé budoucí pásky | **903 223,07** | 5185,93 | 820 244 | 0 |

Všechno jsou souvislé účty na totožné první hodině R2, nikoliv součet pěti resetovaných walk-forward účtů. Neporovnávat tato čísla přímo s dřívějším HB5 +9994,64 nebo +14498,87, které měřily jiné účtování/fit protokoly.

Nejlepší oracle má asi **16,30×** PnL současného HB5 na tomto souvislém replayi. To neznamená, že realistická strategie může převzít zbylý rozdíl: oracle záměrně zná budoucnost a nemá použitelnou live predikci.

Jednotky jsou ceny v ticích × loty; nelze je bez znalosti hodnoty ticku převést na koruny nebo dolary.

## Co oracle skutečně umí

Použil jsem existující `max_gain.py`, beze změny obchodní logiky:

1. Rekonstruuje celou market-only pásku a najde dosažitelná taker aktivační okna a maker příležitosti.
2. Zpětné dynamické programování plánuje obchody s vědomím celé budoucnosti a cílovým inventory pásmem ±100.
3. Plán se přehraje v reálném native enginu. Ten rozhoduje o skutečných fillech, FIFO, sdílené knize, 5ms latenci, zamítnutích, pokutách a terminálním ocenění.
4. Druhá, předem stanovená iterace omezí nerealizované maker příležitosti podle skutečných fillů prvního replaye a znovu plánuje.

Výsledky obou pokusů jsou zachované:

| Iterace | Plánovací hodnota | Skutečné PnL po pokutách | Pokuta |
| --- | ---: | ---: | ---: |
| 0 | 1 034 815 | 885 729,41 | 6854,59 |
| 1 | 968 516 | **903 223,07** | 5185,93 |

**Plánovacích 968 516 není dosažený zisk ani certifikovaná horní mez.** Plán vychází z trhu bez našich zásahů, zatímco skutečné obchody změní knihu i následující matching. Ve druhé iteraci stále chybělo 31 047 plánovaných maker lotů. Počet iterací byl předem pevně dva; neproběhl další sweep.

Cílové pásmo ±100 také není tvrzení, že nedošlo ke krátkým překročením: plán používá maker objednávky a následné guard obchody. Engine za skutečná překročení naúčtoval uvedenou pokutu. Platí standardní hard potential-position limit 1000, public depth 20, nulové fees a 5ms send/cancel/modify pravidla.

## Co přesně zbývá neznámé

Globální maximum není vyřešené. Nejsilnější korektní tvrzení je:

`maximální možné PnL na této train pásce ≥ 903 223,07`.

Zkusil jsem i existující `maximum_pnl.py`, který počítá lifetime/volume horní mez s integer certificate. Jeho aktuální důkaz terminálního ocenění ale vyžaduje poslední nezrušený G buy. R2 train končí G sell objednávkou, a proto certifikátor správně odmítl výsledek zprávou `No terminal price cap proved: require an uncancelled final G buy`. Tento guard jsem neobešel a horní mez pro obecnou nenulovou koncovou inventory není certifikovaná.

Existující statická relaxace dává **866 079 636** jako horní mez pouze pro strategie, které skončí s nulovou inventory. Ignoruje čas, rušení, zánik IOC, spotřebu trhu, fronty, latenci a mezilehlé position limity. Je tedy extrémně volná. Nejlepší naměřený oracle skutečně končí flat, takže ji splňuje; číslo není odhad realizovatelné kapacity a nepokrývá obecný případ nenulové koncové pozice.

Pro další zpřesňování má smysl zlepšit plán/refinement nebo důkaz horní meze. Není korektní vydávat nejvyšší nalezený replay za matematické optimum.

## Data a ověření

- Pouze locked R2 train `[67,3600000000)` µs, **1 313 720 událostí**, poslední v 3599997532 µs. Validation a test se ekonomicky nečetly.
- Zdrojový CSV hash `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.
- Byte-preserved train prefix hash `4be5b9521e9d57b335d0a68c54723214936cdccf5fc3db00ac95d061e838661b`. Při kopírování se na hranici nejdřív čte jen timestamp.
- Oba oracle výsledky a headline HB5 mají potvrzený backend `simulator._engine_native`. Prefix identity a execution config jsou shodné.
- Existující cílené testy: max_gain 3/3, maximum_pnl 6/6, hindsight_pnl 5/5. Syntetické testy podporují použité mechanismy, neprokazují globální optimálnost skutečné pásky.
- `verify.py` kontroluje skutečné uložené výsledky, identity zdrojů, konfiguraci, inventář a cash + terminální ocenění − pokuta = PnL. K dispozici je i přesný log odmítnutého certifikátoru.
- První srovnávací HB5 import v izolovaném worktree spadl do Python reference. Tento výsledek je zachován jako `reference-python-baseline.json`; po explicitním výběru projektu a native assertion byl HB5 znovu přehrán a všechny result hodnoty se shodují. Headline používá výhradně native běh.
- Staré pole `pnl_at` a CLI řádky pro 7200/9600 s jsou legacy diagnostika nástroje; na hodinové pásce pouze opakují poslední hodnotu. Nejsou to R2 data po train cutoffu a nepoužíváme je pro žádné tvrzení.

Žádná strategie nebyla odeslána. Oracle používající budoucnost není live/submission kandidát. Výsledek odpovídá na velikost dosažitelného hindsight zisku na veřejném R2 train, nikoliv na private data nebo realistickou očekávanou výkonnost.

[Ověřený souhrn](results/verified-summary.json), [maker/taker oracle](results/maker-taker-oracle.json), [IOC oracle](results/ioc-oracle.json), [native HB5](results/native-baseline.json), [přesná reprodukce](REPRODUCE.md).
