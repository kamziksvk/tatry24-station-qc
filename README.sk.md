# Tatry24 Station QC

[English documentation](README.md) · [Vydania](https://github.com/kamziksvk/tatry24-station-qc/releases) · [Ako prispieť](CONTRIBUTING.md)

Táto knižnica vznikla pri práci na [počasí Tatry24 pre Tatranskú Lomnicu](https://pocasie.tatry24.sk/). Spracúva už získané údaje. Funguje aj bez internetu a bez účtu u poskytovateľa počasia.

## Kedy pomôže

Stanica vo výške 2 635 m hlási teplotu −12 °C, tlak 718 hPa a vlhkosť 101 %. Kontrola vyradí chybnú vlhkosť a ponechá teplotu aj tlak. Pri kontrole tlaku treba použiť tlak priamo na stanici pred prepočtom na hladinu mora.

Pri zmene času sa môže údaj 02:30 v miestnom čase vyskytnúť dvakrát. Funkcia `civil` v takom prípade vráti `None`, kým volajúci neurčí, o ktorý výskyt ide. Pre dávky meraní bez označenia časového pásma je k dispozícii [ukážka spracovania](examples/clock.py).

## Spustenie

V rozbalenom zdrojovom kóde použi Python 3.11 alebo novší a virtuálne prostredie.

```sh
python -m pip install -e ".[test]"
python -m pytest -q
python examples/clock.py
```

[Anglická dokumentácia](README.md) obsahuje poradie polí, jednotky a hranice kontrol. Príklady používajú vymyslené merania. Pri inom intervale zberu alebo odlišných jednotkách treba upraviť vstupy. Výsledok kontroly sám osebe nezaručuje správnosť merania.

Hlavným správcom je [@kamziksvk](https://github.com/kamziksvk). Podnety prijímame aj v slovenčine. Kód je dostupný pod [GNU GPL verzie 3](LICENSE).
