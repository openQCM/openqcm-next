# Licensing

Copyright (C) openQCM / Novaetech S.r.l. Three licences apply, by kind of content. Folders that exist on one branch only are
listed all the same.

| content | where | licence | text |
|---|---|---|---|
| software, firmware, analysis scripts | every source file of the repository (`software/`, `firmware/`, the scripts in `research/`) | GNU General Public License, version 3 or later (GPL-3.0-or-later) | [`LICENSE`](LICENSE) |
| measured data, documentation, manuscripts and their figures | data, text and figure files (`research/`, `docs/` except the two folders below, the Markdown files) | Creative Commons Attribution 4.0 International (CC BY 4.0) | [`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt) |
| electronic schematic | `docs/schematic/`, `archive/schematic/` | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) | [`LICENSES/CC-BY-SA-4.0.txt`](LICENSES/CC-BY-SA-4.0.txt) |

To attribute the data, the documentation or the schematic, name "openQCM / Novaetech S.r.l.", link this repository, give the
licence and say whether you changed the material.

## Third-party material

These files keep the licence of their authors and are not covered by the table above:

| material | where | licence |
|---|---|---|
| ADC library (Pedro Villanueva) | `firmware/*/src/ADC/`, also under `archive/` | MIT, in the header of each file |
| InternalTemperature library (LAtimes2) | `firmware/*/src/InternalTemperature.*`, also under `archive/` | MIT, in the header of each file |
| MCP9808 driver (Adafruit Industries) | `firmware/*/src/Adafruit_MCP9808.*`, also under `archive/` | BSD, as stated in the file |
| component data sheets | `docs/datasheet/` | property of the manufacturers, copied for reference |
| section and figures of Johannsmann, Langhoff and Leppin, *Sensors* 2021, 21, 3490 | `docs/impedance-analysis/literature/johannsmann2021/` (branch `impedance-analysis`) | CC BY 4.0, the authors |

The names openQCM and Novaetech and their logos are not licensed by any of these texts.
