import re
from pathlib import Path
from rapidfuzz import fuzz, process

class TextNormalizer:
    def __init__(self,aliases):
        self.aliases = aliases
        self.flat_aliases={}
        for category in {"faculty","subject","semester","section","day","room","lab"}:
            for canonical,values in aliases.get(category,{}).items():
                for value in [canonical,*values]:
                    self.flat_aliases.setdefault(category,{})[str(value).strip().lower()]=canonical

    @staticmethod
    def normalize(text:str) -> str:
        text=text.lower()
        text=text.replace("’","'")
        text=re.sub(r"\b(\d+)(st|nd|rd|th)\b",r"\1",text)
        text=re.sub(r"[^a-z0-9\s]","",text)
        text=" ".join(text.split())
        return text

    def correct_known_tokens(self,text:str) -> str:
        replacements={"tecahes": "teaches","teahces": "teaches","teachs": "teaches","teacheses": "teaches",
            "occuped": "occupied","ocupied": "occupied","semestr": "semester","semster": "semester",
            "semseter": "semester","facutly": "faculty","faclty": "faculty","timetable": "timetable",
            "schdule": "schedule","schedual": "schedule","labrotory": "laboratory"}

        for bad, good in replacements.items():
            text=re.sub(rf"\b{re.escape(bad)}\b",good,text)
        return text

    def prepare(self,text:str) -> str:
        return self.correct_known_tokens(self.normalize(text))