##############################################################################
#
#  PROJEKT:   Papierflieger 1.0.3 fuer FreeGEOS
#  DATEI:     papfl.gp  -  Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

name     papfl.app
longname "Papierflieger"

# Kennung PAPF mit eigener Hersteller-ID 16506 (Programm und Icon)
tokenchars "PAPF"
tokenid    16506

type   appl, process, single
class  PProcessClass
appobj PApp

heapspace 5000
stack     5000

library geos
library ui
library ansic
library spool

resource AppResource  ui-object
resource Interface    ui-object
resource PrintUI      ui-object
# Die Anzeige laeuft im UI-Thread
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared
# kleine Bilder und Namen fuer die Uebersicht
resource Thumbs       lmem read-only shared
# je Flieger ein Block; gesperrt ist immer nur der gewaehlte
resource Plan0        lmem read-only shared
resource Plan1        lmem read-only shared
resource Plan2        lmem read-only shared
resource Plan3        lmem read-only shared
resource Plan4        lmem read-only shared
resource Plan5        lmem read-only shared
resource Plan6        lmem read-only shared
resource Plan7        lmem read-only shared
resource Plan8        lmem read-only shared
resource Plan9        lmem read-only shared
resource Plan10       lmem read-only shared
resource Plan11       lmem read-only shared
resource Plan12       lmem read-only shared
resource Plan13       lmem read-only shared
resource Plan14       lmem read-only shared
resource Plan15       lmem read-only shared
resource Plan16       lmem read-only shared
resource Plan17       lmem read-only shared
resource Plan18       lmem read-only shared
resource Plan19       lmem read-only shared
resource Plan20       lmem read-only shared
resource Plan21       lmem read-only shared
resource Plan22       lmem read-only shared
resource Plan23       lmem read-only shared
resource DrawCode     code read-only shared
resource PageCode     code read-only shared
resource PrintCode    code read-only shared
resource LogicCode    code read-only shared

export PContentClass
export PPanelClass
