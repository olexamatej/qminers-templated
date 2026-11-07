# Historický přístup k rezervě Round 1

Zachované běhové záznamy v commitu `c7aeb3f34619b82d18d1ac7841dcd42550061687` dokládají dřívější zpracování celé stejné pásky Round 1. Nejde pouze o nepodloženou větu v předregistraci certified-pnl.

`provenance.json:data_sha256` i `report.json:csv_sha256` obsahují `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`. Uložený `last_market_event_us` je `11999999025`, tedy přesně poslední událost zamčeného manifestu, za začátkem rezervy `9600000000` us. Provenance uvádí úspěšný exit code 0.

Zachycený skript souhlasí s hashem uloženým v reportu. Při prvním průchodu zachycuje celý budoucí průběh bid/ask a při druhém jej používá pro hindsight rozhodování. Oba engine replaye volají `run(Path(path))` bez časového omezení. Všech pět uložených hashů zdrojů enginu souhlasí se zachycenými soubory. Přesné cesty, hashe a kontrolovaná pole jsou v [exposure-audit.json](exposure-audit.json).

Audit načetl pouze historické Git objekty a vybraná neekonomická pole provenance. Neotevřel raw pásku, ekonomické metriky výsledků ani křivky rezervy; nespustil replay ani final. Jde o ověření zachovaných dokladů, nikoli nezávislou přítomnost u původního běhu.

Neměnný manifest ani hranice se tím nepřepisují. Tvrzení o týmově dosud neviděném testu však tyto doklady vyvracejí; opakování train z rezervy znovu neviděná data neudělá. Jiný dřívější maker výsledek nebyl pro tento závěr potřeba a jeho ekonomický obsah audit nezkoumal.
