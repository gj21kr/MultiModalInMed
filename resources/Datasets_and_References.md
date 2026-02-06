# Resources: Datasets & References for Multi-Modal Medical AI

This document provides a curated list of open datasets and key references to support the development of **MediSynthetica**. Due to the large size of medical datasets, direct download links and access procedures are provided.

## 1. Open Datasets

### A. Medical Imaging (Radiology)
Focus: Chest X-rays (CXR) and Brain MRI, as they are most common for generalist AI tasks.

*   **MIMIC-CXR-JPG (Chest X-Ray)**
    *   **Description:** A large publicly available dataset of chest radiographs in JPG format with structured labels derived from free-text radiology reports.
    *   **Size:** ~377,000 images, ~227,000 studies.
    *   **Access:** Requires Credentialed Access via PhysioNet.
    *   **Link:** [https://physionet.org/content/mimic-cxr-jpg/](https://physionet.org/content/mimic-cxr-jpg/)
    *   **Use Case:** Disease classification (Pneumonia, Cardiomegaly, etc.) and report generation.

*   **CheXpert**
    *   **Description:** A large dataset of chest radiographs with uncertainty labels and expert comparison.
    *   **Size:** 224,316 chest radiographs of 65,240 patients.
    *   **Access:** Open access (registration required).
    *   **Link:** [https://stanfordmlgroup.github.io/competitions/chexpert/](https://stanfordmlgroup.github.io/competitions/chexpert/)
    *   **Use Case:** Robust training for 14 common observations.

*   **RSNA Pneumonia Detection Challenge**
    *   **Description:** A dataset for identifying pneumonia locations in chest x-rays (bounding boxes provided).
    *   **Link:** [https://www.kaggle.com/c/rsna-pneumonia-detection-challenge/data](https://www.kaggle.com/c/rsna-pneumonia-detection-challenge/data)
    *   **Use Case:** Object detection/localization tasks.

### B. Biosignals (Cardiology & Neurology)
Focus: ECG for cardiac health and EEG for neurological monitoring.

*   **PTB-XL (ECG)**
    *   **Description:** A large dataset of 21,837 clinical 12-lead ECGs from 18,885 patients of 10 second length.
    *   **Format:** Waveform data (WFDB format).
    *   **Link:** [https://physionet.org/content/ptb-xl/](https://physionet.org/content/ptb-xl/)
    *   **Use Case:** Multi-label classification of cardiac arrhythmias.

*   **MIT-BIH Arrhythmia Database**
    *   **Description:** The standard testbed for arrhythmia analysis.
    *   **Link:** [https://physionet.org/content/mitdb/](https://physionet.org/content/mitdb/)
    *   **Use Case:** Heartbeat classification and R-peak detection.

*   **TUH EEG Corpus (Temple University Hospital)**
    *   **Description:** The world's largest public open source EEG database.
    *   **Link:** [https://isip.piconepress.com/projects/tuh_eeg/](https://isip.piconepress.com/projects/tuh_eeg/)
    *   **Use Case:** Seizure detection, anomaly detection in brain waves.

### C. Electronic Medical Records (EMR / Text)
Focus: Structured clinical data and unstructured clinical notes.

*   **MIMIC-IV (Medical Information Mart for Intensive Care)**
    *   **Description:** Comprehensive clinical data for patients admitted to the ICU at Beth Israel Deaconess Medical Center. Includes labs, vitals, medications, and admission details.
    *   **Access:** Requires Credentialed Access (CITI Training required).
    *   **Link:** [https://physionet.org/content/mimiciv/](https://physionet.org/content/mimiciv/)
    *   **Use Case:** Mortality prediction, length of stay prediction, integrating labs with imaging.

*   **MIMIC-IV-Note**
    *   **Description:** Free-text clinical notes (discharge summaries, radiology reports) linked to MIMIC-IV patients.
    *   **Link:** [https://physionet.org/content/mimic-iv-note/](https://physionet.org/content/mimic-iv-note/)
    *   **Use Case:** NLP tasks, summarization, RAG (Retrieval Augmented Generation) source.

*   **PubMed 200k RCT**
    *   **Description:** Abstracts from randomized control trials, labeled for discourse structure.
    *   **Link:** [https://github.com/Franck-Dernoncourt/pubmed-rct](https://github.com/Franck-Dernoncourt/pubmed-rct)
    *   **Use Case:** Fine-tuning LLMs on medical academic text.

---

## 2. Key References & Papers

### A. Multi-Modal Learning in Healthcare
1.  **"Foundations of Multimodal Medical AI"**
    *   *Topic:* General overview of fusing imaging, text, and genomics.
    *   *Search Term:* `Acosta et al. "Multimodal Biomedical AI" Nature Medicine`
2.  **"Med-PaLM: Large Language Models Encode Clinical Knowledge"**
    *   *Topic:* How LLMs (like the one powering ChatGPT Health) are tuned for medical QA.
    *   *Link:* [https://arxiv.org/abs/2212.13138](https://arxiv.org/abs/2212.13138)

### B. Technical Implementations (SOTA Architectures)
3.  **"BioViL: Bio-medical Vision-Language Pre-training"**
    *   *Topic:* Connecting CXR images with radiology reports (Microsoft Research).
    *   *Link:* [https://arxiv.org/abs/2204.09817](https://arxiv.org/abs/2204.09817)
4.  **"ECG Classification using Deep Learning"**
    *   *Topic:* ResNet1d implementation details for time-series.
    *   *Reference:* `Hannun et al. "Cardiologist-level arrhythmia detection..." Nature Medicine`

### C. Tools & Libraries
*   **MONAI (Medical Open Network for AI):** PyTorch framework specifically for medical imaging. [https://monai.io/](https://monai.io/)
*   **Hugging Face `transformers`:** Essential for loading BERT/BioBERT and Vision Transformers.
*   **LangChain:** Framework for building the "Reasoning Agent" connecting the data to the LLM.

---

## 3. Data Access Strategy for Portfolio

Since accessing restricted datasets (MIMIC) takes time (CITI training approval), here is a **Fast-Track Strategy**:

1.  **Start with "CheXpert" (Image) + "PTB-XL" (ECG)**: These are easier to access or have open subsets.
2.  **Synthetic EMR Generation**: Instead of waiting for MIMIC-IV, use tools like `Synthea` to generate realistic FHIR-formatted patient records for testing your data pipeline.
    *   *Synthea Tool:* [https://github.com/synthetichealth/synthea](https://github.com/synthetichealth/synthea)
3.  **Upgrade Later**: Once you have your CITI certification, swap the synthetic/smaller datasets with the full MIMIC-IV suite to demonstrate handling "Big Data."
