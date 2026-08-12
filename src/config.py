
import enum
from enum import Enum
class corpus(Enum):
    SympTEMIST = "SympTEMIST"
    MedProcNER = "MedProcNER"
    DisTEMIST = "DisTEMIST"
    snomedct = "snomedct"

class model(Enum):
    sapbert = 'cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR-large'
    sap_base = 'cambridgeltl/SapBERT-from-PubMedBERT-fulltext'