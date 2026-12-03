"""Reclassify OpenStreetMap health facilities into planning service levels.

Why: OSM tags in Saudi Arabia are noisy. Private dispensaries (مستوصف) and medical complexes (مجمع طبي)
are often tagged amenity=hospital, and government primary-care centres appear as hospital, clinic,
doctors or untagged. Using raw tags would count 774 "hospitals" against an official 499 (GASTAT 2023).

Classes: hospital, phc (government primary health care centre), private_clinic (dispensary,
polyclinic, medical complex), pharmacy, ems (Red Crescent ambulance station), other (dental, lab,
optical, dialysis, non-clinical).

Three methods are compared on a 300-record hand-labelled gold sample (data/raw/health/gold_sample_labelled.csv):
1. raw OSM tags with the naive mapping a planner would use,
2. bilingual keyword rules (Arabic + English, ordered from most to least specific),
3. weakly supervised classifier: character n-gram TF-IDF on the Arabic/English name plus tag tokens,
   logistic regression trained on rule labels of the non-gold records. It generalises to names the
   rules miss (brand names, transliterations, misspellings).
The production label is a hybrid: the rule when one fires, otherwise the classifier.
"""
from __future__ import annotations

import json
import logging
import re

import numpy as np
import pandas as pd
import shapely.wkb
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.preprocessing import OneHotEncoder

from wusool.config import ARTIFACTS, DATA_PROCESSED, DATA_RAW, SEED

log = logging.getLogger(__name__)
CLASSES = ["hospital", "phc", "private_clinic", "pharmacy", "ems", "other"]

_AR_DIAC = re.compile(r"[ً-ْـ]")


def normalize(text: str) -> str:
    t = _AR_DIAC.sub("", str(text or "")).lower()
    t = re.sub("[إأآا]", "ا", t).replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# ordered: the first class whose pattern matches wins
RULES = [
    ("ems", r"هلال (ال)?احمر|red crescent|ambulan|اسعاف"),
    ("pharmacy", r"صيدل|pharma|نهدي|nahdi|\bالدواء\b|dawaa|ليمون|whites|وايتس"),
    ("other", r"اسنان|dental|dentist|\bdent\b|مختبر|\blab\b|laborator|بصريات|نظارات|optic|optical|dialysis|غسيل الكلي|"
              r"امراض الكلي|\bspa\b|massage|parking|محاكاه|الشوون الصحيه"),
    ("phc", r"رعايه (ال)?صحيه (ال)?اوليه|رعايه اوليه|الرعيا?ه الصحيه|مركز صحي|مركز الرعايه|health ?care cent|health cent|"
            r"primary|مركز طب الاسره|family medicine cent|صحه عامه|للصحه العامه"),
    ("private_clinic", r"مستوصف|مجمع|عيادات|عياده|clinic|polyclinic|medical cent|medical complex|مركز طبي|المركز الطبي|"
                       r"medical tower|specialist cent|تخصصي للعيون|برج"),
    ("hospital", r"مستشف|hospital|مدينه (ال)?طبيه|medical city|مدينه الملك"),
]
_RULES = [(c, re.compile(p)) for c, p in RULES]

TAG_MAP = {"hospital": "hospital", "clinic": "phc", "doctors": "private_clinic", "doctor": "private_clinic",
           "pharmacy": "pharmacy", "dentist": "other", "centre": "phc", "laboratory": "other",
           "optometrist": "other", "physiotherapist": "other", "alternative": "other", "dialysis": "other",
           "rehabilitation": "other", "hospice": "other"}


def text_of(df: pd.DataFrame) -> pd.Series:
    cols = [c for c in ["name", "name_en", "name_ar", "name_latin"] if c in df]
    return df[cols].fillna("").astype(str).agg(" ".join, axis=1).map(normalize)


def rule_label(text: str):
    for c, rx in _RULES:
        if rx.search(text):
            return c
    return None


def tag_label(row) -> str:
    for key in ("amenity", "healthcare"):
        v = row.get(key)
        if isinstance(v, str) and v in TAG_MAP:
            return TAG_MAP[v]
    return "other"


class FacilityClassifier:
    def __init__(self):
        self.tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, sublinear_tf=True)
        self.ohe = OneHotEncoder(handle_unknown="ignore")
        self.clf = LogisticRegression(max_iter=3000, C=4.0, class_weight="balanced", random_state=SEED)

    @staticmethod
    def _tags(df):
        return df[["amenity", "healthcare"]].fillna("none").astype(str)

    def fit(self, df: pd.DataFrame, y):
        X = hstack([self.tfidf.fit_transform(text_of(df)), self.ohe.fit_transform(self._tags(df))])
        self.clf.fit(X, y)
        return self

    def predict_proba(self, df):
        X = hstack([self.tfidf.transform(text_of(df)), self.ohe.transform(self._tags(df))])
        return self.clf.predict_proba(X)

    def predict(self, df):
        p = self.predict_proba(df)
        return self.clf.classes_[p.argmax(1)], p.max(1)


def load_osm() -> pd.DataFrame:
    h = pd.read_parquet(DATA_RAW / "health" / "hotosm_sau_health_facilities.parquet")
    geo = [shapely.wkb.loads(bytes(g)) for g in h["geom"]]
    h["lon"] = [g.representative_point().x for g in geo]
    h["lat"] = [g.representative_point().y for g in geo]
    return h.drop(columns=["geom", "bbox"])


def _score(y, p):
    return {"accuracy": round(accuracy_score(y, p), 3), "macro_f1": round(f1_score(y, p, average="macro", labels=CLASSES, zero_division=0), 3),
            "hospital_f1": round(f1_score(y, p, labels=["hospital"], average="macro", zero_division=0), 3),
            "phc_f1": round(f1_score(y, p, labels=["phc"], average="macro", zero_division=0), 3)}


def dedupe(f: pd.DataFrame, radius_m: float = 150) -> pd.DataFrame:
    """OSM often maps a hospital twice (building outline + point). Merge same-class records within radius."""
    from scipy.spatial import cKDTree
    keep = np.ones(len(f), dtype=bool)
    xy = np.c_[f.lon * 111_320 * np.cos(np.radians(24)), f.lat * 110_574]
    for c in CLASSES:
        idx = np.where(f["category"].values == c)[0]
        if len(idx) < 2:
            continue
        t = cKDTree(xy[idx])
        for a, b in sorted(t.query_pairs(radius_m)):
            if keep[idx[a]] and keep[idx[b]]:
                keep[idx[b]] = False
    return f[keep].reset_index(drop=True)


def run() -> dict:
    h = load_osm()
    gold = pd.read_csv(DATA_RAW / "health" / "gold_sample_labelled.csv")
    h["text"] = text_of(h)
    h["rule"] = h["text"].map(rule_label)
    h["tag"] = h.apply(tag_label, axis=1)

    holdout = pd.read_csv(DATA_RAW / "health" / "holdout_labelled.csv")
    is_gold = h["id"].isin(gold["id"]) | h["id"].isin(holdout["id"])
    train = h[~is_gold & h["rule"].notna()]
    model = FacilityClassifier().fit(train, train["rule"])

    results = {"weak_label_train_records": int(len(train)),
               "rule_coverage_all_osm": round(float(h["rule"].notna().mean()), 3)}
    # "development" = the sample the rules were written against (optimistic);
    # "holdout" = labelled after the rules were frozen (the honest estimate)
    for split, ref in (("development", gold), ("holdout", holdout)):
        g = ref[ref.label != "unverifiable"].merge(h.drop_duplicates("id"), on="id", suffixes=("_gold", ""))
        y = g["label"].values
        ml, _ = model.predict(g)
        hybrid = np.where(g["rule"].notna(), g["rule"], ml)
        results[split] = {
            "records": int(len(ref)), "verifiable": int(len(g)),
            "raw_osm_tags": _score(y, g["tag"].values),
            "keyword_rules": _score(y, g["rule"].fillna("other").values),
            "weakly_supervised_classifier": _score(y, ml),
            "hybrid_rules_then_classifier": _score(y, hybrid),
            "hybrid_report": classification_report(y, hybrid, labels=CLASSES, output_dict=True, zero_division=0),
        }

    # production labels
    ml_all, conf = model.predict(h)
    h["category"] = np.where(h["rule"].notna(), h["rule"], ml_all)
    h["confidence"] = np.where(h["rule"].notna(), 0.95, conf).round(3)
    h["label_source"] = np.where(h["rule"].notna(), "rule", "classifier")
    named = h["text"].str.len() > 0
    # unnamed features with weak evidence are kept but flagged
    h.loc[~named & (h["confidence"] < 0.6), "label_source"] = "unverified"
    raw_hospital = int((h.amenity == "hospital").sum())
    f = dedupe(h)
    out = f[["id", "lon", "lat", "name", "name_en", "amenity", "healthcare", "operator_type",
             "category", "confidence", "label_source"]].copy()
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    out.to_parquet(DATA_PROCESSED / "facilities.parquet")
    results["osm_records"] = int(len(h))
    results["after_dedupe"] = int(len(out))
    results["raw_amenity_hospital"] = raw_hospital
    results["category_counts"] = out["category"].value_counts().to_dict()
    results["reclassified_share"] = round(float((h["category"] != h["tag"]).mean()), 3)
    ARTIFACTS.mkdir(exist_ok=True)
    (ARTIFACTS / "facility_classification.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    log.info("facility classification: %s", {k: ({m: x for m, x in v.items() if m != "hybrid_report"} if isinstance(v, dict) else v) for k, v in results.items()})
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    run()
