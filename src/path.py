from pathlib import Path

root = Path(__file__).parent.parent

data = root / 'data'
models = root / 'models'
output = root / 'output'
results = root / 'results'

output_model = output / 'model'
output_faiss_embedding = output / 'faiss_embedding.npy'
output_searching_embedding = output / 'searching_embedding.npy'

data_dataset= data / "dataset"
data_dataset_snomed = data_dataset / "snomed"

snomed_train_annotation = data_dataset_snomed / "train_annotations.csv"
snomed_dev_annotation = data_dataset_snomed / "dev_annotations.csv"
snomed_train_note = data_dataset_snomed / "train_notes.csv"
snomed_dev_note = data_dataset_snomed / "dev_notes.csv"
snomed_terms = data_dataset_snomed / "flattened_terminology.csv"
