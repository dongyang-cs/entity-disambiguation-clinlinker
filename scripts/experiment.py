import sys
import os
import pandas as pd
import numpy as np


sys.path.append(os.path.join(os.getcwd(), 'src'))

from utils import load_corpus_data
from metrics import calculate_topk_accuracy
import faissEncoder as faiss_enc
from utils import Snomed_Dataset
import config

from crossEncoder import CrossEncoderReranker

models = []
results = []
# F_TYPE = "FlatIP"
F_TYPE = "FlatL2"
MAX_LENGTH = 256
TOP_N = 2
TOP_K_VALUES = [1,5,10]

snomed_dataset = Snomed_Dataset()

test_df, train_df, terms = snomed_dataset.get_dataset()
# link_gaz_df = pd.concat([train_df[['code', 'term']], gaz_df[['code', 'term']]], ignore_index=True) 
# no_code_count = test_df['code'].str.contains('NO_CODE').sum()
# composite_count = test_df['code'].str.contains(r'\+').sum()
# print(f"Number of NO_CODE: {no_code_count}")
# print(f"Number of composite(+): {composite_count}")
# test_df = test_df[~test_df['code'].str.contains('NO_CODE|\+', regex=True)]

# print(gaz_df.head())
class Experiment:
    def __init__(self, F_TYPE, MAX_LENGTH, terms):
        # self.model = model
        self.F_TYPE = F_TYPE
        self.MAX_LENGTH = MAX_LENGTH
        self.terms = terms
        self.result_path = 'output/result'

    def clinlinker(self, model, terms):
        trained_model = 'output/model/snomedct/cef_snomedct_sim_cand_200_epoch_1_bs_128'
        train_5_model = 'output/model/snomedct/cef_snomedct_sim_cand_200_epoch_5_bs_128'
        train_2_model = 'output/model/snomedct/cef_snomedct_sim_cand_200_epoch_2_bs_128'
        faiss_encoder = faiss_enc.FaissEncoder(trained_model, F_TYPE, MAX_LENGTH, terms)
        faiss_encoder.fit_faiss()
        candidates, codes, _ = faiss_encoder.get_candidates(test_df["term"].tolist(), k=20)
        clinlinker_granparent_preds = test_df.copy()
        print(f"test_df len: {len(test_df)}, candidates len: {len(candidates)}, codes len: {len(codes)}")
        clinlinker_granparent_preds["candidates"] = candidates
        clinlinker_granparent_preds["codes"] = codes
        models.append("ClinLinker-KB-GP")
        results.append(clinlinker_granparent_preds)
# del faiss_encoder

    def run(self, model_name, experiment_name):
        faiss_encoder = faiss_enc.FaissEncoder(model_name, F_TYPE, MAX_LENGTH, terms)
        faiss_encoder.fit_faiss()
        candidates, codes, _ = faiss_encoder.get_candidates(test_df["term"].tolist(), k=200)
        baseline_preds = test_df.copy()
        baseline_preds["candidates"] = candidates
        baseline_preds["codes"] = codes
        models.append(experiment_name)
        results.append(baseline_preds)


    def spbert_base(self):
        faiss_encoder = faiss_enc.FaissEncoder(config.model.sap_base.value, F_TYPE, MAX_LENGTH, terms)
        faiss_encoder.fit_faiss()
        candidates, codes, _ = faiss_encoder.get_candidates(test_df["term"].tolist(), k=200)
        baseline_preds = test_df.copy()
        baseline_preds["candidates"] = candidates
        baseline_preds["codes"] = codes
        models.append("SapBERT-base")
        results.append(baseline_preds)
# del faiss_encoder
    def result(self):
        print("Results:")
        for result, model in zip(results, models):
            print(model)
            print(calculate_topk_accuracy(result, TOP_K_VALUES))
            print()


class Retrieve_Model:
    def __init__(self, model_name, F_TYPE, MAX_LENGTH, terms):
        self.model_name = model_name
        self.F_TYPE = F_TYPE
        self.MAX_LENGTH = MAX_LENGTH
        self.terms = terms

        self.faiss_encoder = faiss_enc.FaissEncoder(model_name, F_TYPE, MAX_LENGTH, terms)
        self.faiss_encoder.fit_faiss()
    
    def predict(self, test_df):
        candidates, codes, _ = self.faiss_encoder.get_candidates(test_df["term"].tolist(), k=20)

        return  candidates, codes 


class Pipeline:
    def __init__(self,  terms, retrive_model, rerank_model, F_TYPE, MAX_LENGTH):
        self.terms = terms
        self.retrive_model = Retrieve_Model(retrive_model, F_TYPE, MAX_LENGTH, terms)
        self.rerank_model:CrossEncoderReranker = CrossEncoderReranker(rerank_model)
        self.F_TYPE = F_TYPE
        self.MAX_LENGTH = MAX_LENGTH

    def run(self, test_df):
        candidates, codes = self.retrive_model.predict(test_df)
        test_df["candidates"] = candidates
        test_df["codes"] = codes
        reranked_preds = self.rerank_model.rerank_candidates(test_df, "term", "candidates", "codes")
        return reranked_preds
    
    def result(self, output_df):
        print("Results:")
        print(calculate_topk_accuracy(output_df, TOP_K_VALUES))
        print()



if  __name__ == "__main__":
    # experiment = Experiment(F_TYPE, MAX_LENGTH, terms)
    # experiment.clinlinker(F_TYPE, MAX_LENGTH, terms)
    # experiment.run(config.model.sap_base.value, "SapBERT-base")
    # experiment.run('output/model/snomedct/cef_snomedct_sim_FlatL2_cand_200_epoch_1_bs_128',"sapbert_flatl2")
    # experiment.result()

    pipeline = Pipeline(terms, config.model.sapbert.value, "output/model/snomedct/cef_snomedct_sim_FlatL2_cand_200_epoch_1_bs_128", F_TYPE, MAX_LENGTH)
    output_df = pipeline.run(test_df)
    pipeline.result(output_df)