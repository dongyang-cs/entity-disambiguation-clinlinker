import sys
import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from itertools import combinations
import textwrap

sys.path.append(os.path.join(os.getcwd(), 'src'))

from utils import load_corpus_data
from metrics import calculate_topk_accuracy
import faissEncoder as faiss_enc
from utils import Snomed_Dataset

models = []
results = []
F_TYPE = "FlatIP"
MAX_LENGTH = 256
TOP_N = 2
TOP_K_VALUES = [1,5,10]

snomed_dataset = Snomed_Dataset()

test_df, train_df,terms = snomed_dataset.get_dataset()
# link_gaz_df = pd.concat([train_df[['code', 'term']], gaz_df[['code', 'term']]], ignore_index=True) 
# no_code_count = test_df['code'].str.contains('NO_CODE').sum()
# composite_count = test_df['code'].str.contains(r'\+').sum()
# print(f"Number of NO_CODE: {no_code_count}")
# print(f"Number of composite(+): {composite_count}")
# test_df = test_df[~test_df['code'].str.contains('NO_CODE|\+', regex=True)]

# print(gaz_df.head())

# faiss_encoder = faiss_enc.FaissEncoder("ICB-UMA/ClinLinker-KB-GP", F_TYPE, MAX_LENGTH, terms)
# faiss_encoder.fit_faiss()
# candidates, codes, _ = faiss_encoder.get_candidates(test_df["term"].tolist(), k=200)
# clinlinker_granparent_preds = test_df.copy()
# clinlinker_granparent_preds["candidates"] = candidates
# clinlinker_granparent_preds["codes"] = codes
# models.append("ClinLinker-KB-GP")
# results.append(clinlinker_granparent_preds)
# # del faiss_encoder


faiss_encoder = faiss_enc.FaissEncoder("cambridgeltl/SapBERT-UMLS-2020AB-all-lang-from-XLMR-large", F_TYPE, MAX_LENGTH, terms)
faiss_encoder.fit_faiss()
candidates, codes, _ = faiss_encoder.get_candidates(test_df["term"].tolist(), k=200)
baseline_preds = test_df.copy()
baseline_preds["candidates"] = candidates
baseline_preds["codes"] = codes
models.append("SapBERT-XLM-R-large")
results.append(baseline_preds)
# del faiss_encoder

print("Results:")
for result, model in zip(results, models):
    print(model)
    print(calculate_topk_accuracy(result, TOP_K_VALUES))
    print()